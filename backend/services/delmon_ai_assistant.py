"""
🧠 مساعد دلمون الذكي - النظام الأساسي للذكاء الاصطناعي
نظام متقدم للتحليل المالي والإداري مع حماية البيانات الحساسة
"""

import os
import logging
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
import json
import re
from dataclasses import dataclass
from enum import Enum

from sqlalchemy import create_engine, text
from ..config.database_config import DatabaseConfig, SecurityConfig, AI_CONFIG

# إعداد نظام التسجيل
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AnalysisType(Enum):
    """أنواع التحليلات المدعومة"""
    FINANCIAL = "financial_analysis"
    PERFORMANCE = "performance_metrics" 
    TREND = "trend_analysis"
    RISK = "risk_assessment"
    PREDICTIVE = "predictive_modeling"
    CUSTOMER = "customer_analysis"
    OPERATIONAL = "operational_analysis"

class SecurityLevel(Enum):
    """مستويات الأمان"""
    RED = "RED"        # ممنوع تماماً
    YELLOW = "YELLOW"  # تحذير وتأكيد
    GREEN = "GREEN"    # آمن

@dataclass
class AnalysisRequest:
    """طلب تحليل من المستخدم"""
    query: str
    analysis_type: AnalysisType
    user_role: str = "ANALYST"
    language: str = "ar"
    max_results: int = 100
    include_charts: bool = True

@dataclass
class AnalysisResult:
    """نتيجة التحليل"""
    success: bool
    data: Optional[pd.DataFrame] = None
    summary: Optional[Dict[str, Any]] = None
    insights: Optional[List[str]] = None
    recommendations: Optional[List[str]] = None
    security_warnings: Optional[List[str]] = None
    charts: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None

class DelmonAIAssistant:
    """
    🤖 مساعد دلمون الذكي - النظام الأساسي
    نظام ذكاء اصطناعي متقدم للتحليل المالي والإداري
    """
    
    def __init__(self):
        self.db_config = DatabaseConfig()
        self.security_config = SecurityConfig()
        self.engine = None
        self.database_schema = {}
        self.user_context = {}
        
        # إعداد قاعدة البيانات
        self._initialize_database()
        
        # تحميل معلومات قاعدة البيانات
        self._load_database_schema()
        
        logger.info("🚀 تم تهيئة مساعد دلمون الذكي بنجاح")
    
    def _initialize_database(self):
        """تهيئة اتصال قاعدة البيانات"""
        try:
            self.engine = self.db_config.create_engine()
            logger.info("✅ تم تهيئة قاعدة البيانات بنجاح")
        except Exception as e:
            logger.error(f"❌ فشل في تهيئة قاعدة البيانات: {str(e)}")
            raise
    
    def _load_database_schema(self):
        """تحميل معلومات هيكل قاعدة البيانات"""
        try:
            with self.engine.connect() as connection:
                # استعلام معلومات الجداول
                tables_query = text("""
                    SELECT 
                        t.table_name,
                        (SELECT COUNT(*) FROM information_schema.columns 
                         WHERE table_name = t.table_name) as column_count,
                        t.table_type
                    FROM information_schema.tables t 
                    WHERE t.table_schema = 'dbo'
                    ORDER BY t.table_name
                """)
                
                tables_df = pd.read_sql(tables_query, connection)
                
                # تحميل معلومات الأعمدة لكل جدول
                for _, table_row in tables_df.iterrows():
                    table_name = table_row['table_name']
                    
                    columns_query = text(f"""
                        SELECT 
                            column_name,
                            data_type,
                            character_maximum_length,
                            is_nullable,
                            column_default,
                            CASE 
                                WHEN column_name LIKE '%id%' OR column_name LIKE '%ID%' THEN 'مفتاح محتمل'
                                WHEN column_name LIKE '%date%' OR column_name LIKE '%time%' THEN 'حقل زمني'
                                WHEN data_type IN ('money', 'decimal', 'float', 'numeric') THEN 'حقل مالي'
                                ELSE 'حقل عادي'
                            END as field_type_ar
                        FROM information_schema.columns 
                        WHERE table_name = '{table_name}'
                        ORDER BY ordinal_position
                    """)
                    
                    columns_df = pd.read_sql(columns_query, connection)
                    
                    self.database_schema[table_name] = {
                        'columns': columns_df.to_dict('records'),
                        'row_count': table_row['column_count'],
                        'table_type': table_row['table_type']
                    }
                
                logger.info(f"📊 تم تحميل معلومات {len(self.database_schema)} جدول")
                
        except Exception as e:
            logger.error(f"❌ فشل في تحميل معلومات قاعدة البيانات: {str(e)}")
    
    def get_database_overview(self) -> Dict[str, Any]:
        """
        📋 نظرة عامة على قاعدة البيانات
        يعيد معلومات مفصلة عن هيكل قاعدة البيانات
        """
        overview = {
            "database_name": self.db_config.DB_NAME,
            "total_tables": len(self.database_schema),
            "tables_summary": [],
            "key_insights": []
        }
        
        for table_name, table_info in self.database_schema.items():
            table_summary = {
                "name": table_name,
                "columns_count": len(table_info['columns']),
                "key_columns": [col['column_name'] for col in table_info['columns'] 
                              if col['field_type_ar'] in ['مفتاح محتمل', 'حقل مالي']],
                "data_types": list(set([col['data_type'] for col in table_info['columns']]))
            }
            overview["tables_summary"].append(table_summary)
        
        # إضافة إحصائيات ذكية
        financial_tables = [t for t in overview["tables_summary"] 
                          if any('money' in dt or 'decimal' in dt for dt in t['data_types'])]
        
        if financial_tables:
            overview["key_insights"].append(f"🏦 تم العثور على {len(financial_tables)} جدول يحتوي على بيانات مالية")
        
        return overview
    
    def analyze_query(self, request: AnalysisRequest) -> AnalysisResult:
        """
        🔍 تحليل استعلام المستخدم وتقديم النتائج الذكية
        """
        try:
            # 1. فحص الأمان
            security_check = self.security_config.check_query_security(
                request.query, request.user_role
            )
            
            if not security_check["is_safe"]:
                return AnalysisResult(
                    success=False,
                    error_message=f"🔒 استعلام محظور: يحتوي على كلمات محظورة {security_check['blocked_keywords']}",
                    security_warnings=security_check["warnings"]
                )
            
            # 2. تحليل نوع الاستعلام
            query_intent = self._analyze_query_intent(request.query)
            
            # 3. تنفيذ الاستعلام
            data = self._execute_smart_query(request, query_intent)
            
            # 4. إنشاء الرؤى والتوصيات
            insights = self._generate_insights(data, query_intent)
            recommendations = self._generate_recommendations(data, query_intent)
            
            # 5. إنشاء الملخص
            summary = self._create_summary(data, insights, recommendations)
            
            return AnalysisResult(
                success=True,
                data=data,
                summary=summary,
                insights=insights,
                recommendations=recommendations,
                security_warnings=security_check.get("warnings", [])
            )
            
        except Exception as e:
            logger.error(f"❌ خطأ في تحليل الاستعلام: {str(e)}")
            return AnalysisResult(
                success=False,
                error_message=f"خطأ في التحليل: {str(e)}"
            )
    
    def _analyze_query_intent(self, query: str) -> Dict[str, Any]:
        """تحليل قصد المستخدم من الاستعلام"""
        query_lower = query.lower()
        
        intent = {
            "type": "general",
            "keywords": [],
            "tables_mentioned": [],
            "metrics_requested": [],
            "time_period": None
        }
        
        # تحديد نوع التحليل المطلوب
        if any(word in query_lower for word in ['مبيعات', 'إيرادات', 'أرباح', 'مالي']):
            intent["type"] = "financial"
        elif any(word in query_lower for word in ['أداء', 'كفاءة', 'إنتاجية']):
            intent["type"] = "performance"
        elif any(word in query_lower for word in ['عملاء', 'زبائن', 'عميل']):
            intent["type"] = "customer"
        elif any(word in query_lower for word in ['موظفين', 'موظف', 'فريق']):
            intent["type"] = "hr"
        
        # البحث عن الجداول المذكورة
        for table_name in self.database_schema.keys():
            if table_name.lower() in query_lower:
                intent["tables_mentioned"].append(table_name)
        
        # تحديد الفترة الزمنية
        if any(word in query_lower for word in ['اليوم', 'يومي']):
            intent["time_period"] = "daily"
        elif any(word in query_lower for word in ['الأسبوع', 'أسبوعي']):
            intent["time_period"] = "weekly"
        elif any(word in query_lower for word in ['الشهر', 'شهري']):
            intent["time_period"] = "monthly"
        elif any(word in query_lower for word in ['السنة', 'سنوي']):
            intent["time_period"] = "yearly"
        
        return intent
    
    def _execute_smart_query(self, request: AnalysisRequest, intent: Dict[str, Any]) -> pd.DataFrame:
        """تنفيذ استعلام ذكي بناءً على قصد المستخدم"""
        
        # إذا كان هناك جداول محددة، استخدمها
        if intent["tables_mentioned"]:
            main_table = intent["tables_mentioned"][0]
            query = f"SELECT TOP {request.max_results} * FROM {main_table}"
        else:
            # استعلام افتراضي للحصول على نظرة عامة
            # نبحث عن جدول يبدو أنه يحتوي على بيانات مهمة
            suitable_tables = self._find_suitable_tables(intent["type"])
            if suitable_tables:
                main_table = suitable_tables[0]
                query = f"SELECT TOP {request.max_results} * FROM {main_table}"
            else:
                # استعلام عام لمعلومات قاعدة البيانات
                query = """
                SELECT 
                    table_name,
                    (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = t.table_name) as columns_count
                FROM information_schema.tables t 
                WHERE table_schema = 'dbo'
                ORDER BY table_name
                """
        
        try:
            with self.engine.connect() as connection:
                df = pd.read_sql(text(query), connection)
                return df
        except Exception as e:
            logger.error(f"❌ فشل في تنفيذ الاستعلام: {str(e)}")
            return pd.DataFrame()
    
    def _find_suitable_tables(self, analysis_type: str) -> List[str]:
        """البحث عن الجداول المناسبة لنوع التحليل"""
        suitable_tables = []
        
        for table_name, table_info in self.database_schema.items():
            columns = [col['column_name'].lower() for col in table_info['columns']]
            
            if analysis_type == "financial":
                if any(word in ' '.join(columns) for word in ['price', 'amount', 'total', 'cost', 'revenue']):
                    suitable_tables.append(table_name)
            elif analysis_type == "customer":
                if any(word in ' '.join(columns) for word in ['customer', 'client', 'name', 'email']):
                    suitable_tables.append(table_name)
            elif analysis_type == "hr":
                if any(word in ' '.join(columns) for word in ['employee', 'staff', 'salary', 'department']):
                    suitable_tables.append(table_name)
        
        return suitable_tables
    
    def _generate_insights(self, data: pd.DataFrame, intent: Dict[str, Any]) -> List[str]:
        """إنشاء رؤى ذكية من البيانات"""
        insights = []
        
        if data.empty:
            insights.append("⚠️ لا توجد بيانات متاحة للتحليل")
            return insights
        
        # رؤى عامة
        insights.append(f"📊 تم تحليل {len(data)} سجل")
        insights.append(f"📋 عدد الأعمدة: {len(data.columns)}")
        
        # رؤى رقمية
        numeric_columns = data.select_dtypes(include=[np.number]).columns
        if len(numeric_columns) > 0:
            insights.append(f"🔢 عدد الأعمدة الرقمية: {len(numeric_columns)}")
            
            for col in numeric_columns[:3]:  # أول 3 أعمدة رقمية
                col_stats = data[col].describe()
                insights.append(f"📈 {col}: المتوسط {col_stats['mean']:.2f}, الحد الأقصى {col_stats['max']:.2f}")
        
        # رؤى زمنية
        date_columns = data.select_dtypes(include=['datetime64', 'object']).columns
        date_like_columns = [col for col in date_columns if 'date' in col.lower() or 'time' in col.lower()]
        
        if date_like_columns:
            insights.append(f"📅 تم العثور على {len(date_like_columns)} عمود زمني")
        
        return insights
    
    def _generate_recommendations(self, data: pd.DataFrame, intent: Dict[str, Any]) -> List[str]:
        """إنشاء توصيات ذكية"""
        recommendations = []
        
        if data.empty:
            recommendations.append("🔍 يُنصح بتحديد جداول أو معايير بحث أكثر تفصيلاً")
            return recommendations
        
        # توصيات عامة
        if len(data) < 10:
            recommendations.append("📊 العينة صغيرة - يُفضل تحليل بيانات أكثر للحصول على نتائج أدق")
        
        # توصيات خاصة بنوع التحليل
        if intent["type"] == "financial":
            recommendations.append("💰 يُنصح بتحليل الاتجاهات المالية على فترات زمنية مختلفة")
            recommendations.append("📈 مراقبة مؤشرات الأداء المالي الرئيسية شهرياً")
        
        elif intent["type"] == "customer":
            recommendations.append("👥 تحليل سلوك العملاء يساعد في تحسين الخدمات")
            recommendations.append("🎯 تجزئة العملاء حسب القيمة والنشاط")
        
        elif intent["type"] == "performance":
            recommendations.append("⚡ مراقبة مؤشرات الأداء بشكل دوري")
            recommendations.append("🏆 تحديد أفضل الممارسات وتعميمها")
        
        return recommendations
    
    def _create_summary(self, data: pd.DataFrame, insights: List[str], recommendations: List[str]) -> Dict[str, Any]:
        """إنشاء ملخص شامل للتحليل"""
        return {
            "timestamp": datetime.now().isoformat(),
            "data_overview": {
                "rows": len(data),
                "columns": len(data.columns) if not data.empty else 0,
                "columns_list": data.columns.tolist() if not data.empty else []
            },
            "insights_count": len(insights),
            "recommendations_count": len(recommendations),
            "data_quality": self._assess_data_quality(data)
        }
    
    def _assess_data_quality(self, data: pd.DataFrame) -> Dict[str, Any]:
        """تقييم جودة البيانات"""
        if data.empty:
            return {"quality_score": 0, "issues": ["البيانات فارغة"]}
        
        quality_score = 100
        issues = []
        
        # فحص القيم المفقودة
        missing_percentage = (data.isnull().sum().sum() / (len(data) * len(data.columns))) * 100
        if missing_percentage > 10:
            quality_score -= 20
            issues.append(f"نسبة عالية من القيم المفقودة: {missing_percentage:.1f}%")
        
        # فحص التكرار
        duplicate_percentage = (data.duplicated().sum() / len(data)) * 100
        if duplicate_percentage > 5:
            quality_score -= 15
            issues.append(f"نسبة عالية من السجلات المكررة: {duplicate_percentage:.1f}%")
        
        return {
            "quality_score": max(0, quality_score),
            "missing_percentage": missing_percentage,
            "duplicate_percentage": duplicate_percentage,
            "issues": issues
        }
    
    def get_predefined_reports(self) -> Dict[str, str]:
        """
        📋 التقارير المعدة مسبقاً
        مجموعة من الاستعلامات الشائعة والمفيدة
        """
        return {
            "database_overview": "نظرة عامة على قاعدة البيانات",
            "tables_summary": "ملخص الجداول وأعمدتها", 
            "data_quality_check": "فحص جودة البيانات",
            "recent_activity": "النشاط الأخير",
            "key_metrics": "المؤشرات الرئيسية"
        }
    
    def generate_predefined_report(self, report_type: str) -> AnalysisResult:
        """إنشاء تقرير معد مسبقاً"""
        
        if report_type == "database_overview":
            overview = self.get_database_overview()
            return AnalysisResult(
                success=True,
                summary=overview,
                insights=[
                    f"🗄️ قاعدة البيانات تحتوي على {overview['total_tables']} جدول",
                    f"📊 {len([t for t in overview['tables_summary'] if t['columns_count'] > 5])} جدول يحتوي على أكثر من 5 أعمدة"
                ] + overview['key_insights'],
                recommendations=[
                    "🔍 يُنصح بفهم هيكل البيانات قبل إجراء تحليلات معقدة",
                    "📋 توثيق علاقات الجداول سيحسن دقة التحليلات"
                ]
            )
        
        # يمكن إضافة المزيد من التقارير المعدة مسبقاً هنا
        
        return AnalysisResult(
            success=False,
            error_message=f"نوع التقرير '{report_type}' غير مدعوم"
        )

# دوال مساعدة للاستخدام السريع
def create_delmon_assistant() -> DelmonAIAssistant:
    """إنشاء مثيل من مساعد دلمون الذكي"""
    return DelmonAIAssistant()

def quick_analysis(query: str, user_role: str = "ANALYST") -> Dict[str, Any]:
    """تحليل سريع لاستعلام"""
    assistant = create_delmon_assistant()
    request = AnalysisRequest(
        query=query,
        analysis_type=AnalysisType.FINANCIAL,
        user_role=user_role
    )
    
    result = assistant.analyze_query(request)
    
    return {
        "success": result.success,
        "summary": result.summary,
        "insights": result.insights,
        "recommendations": result.recommendations,
        "error": result.error_message
    }

if __name__ == "__main__":
    # اختبار سريع للنظام
    print("🤖 اختبار مساعد دلمون الذكي...")
    
    try:
        assistant = create_delmon_assistant()
        overview = assistant.get_database_overview()
        
        print(f"✅ النظام يعمل بنجاح!")
        print(f"📊 قاعدة البيانات: {overview['database_name']}")
        print(f"🗄️ عدد الجداول: {overview['total_tables']}")
        
        # اختبار تحليل سريع
        result = quick_analysis("نظرة عامة على البيانات")
        print(f"🔍 اختبار التحليل: {'نجح' if result['success'] else 'فشل'}")
        
    except Exception as e:
        print(f"❌ خطأ في الاختبار: {str(e)}")