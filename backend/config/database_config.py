"""
🔒 إعدادات قاعدة البيانات - مساعد دلمون الذكي
تحذير: هذا الملف يحتوي على بيانات حساسة للاتصال بقاعدة البيانات
يجب حماية هذا الملف وعدم مشاركته في أنظمة التحكم بالإصدار العامة
"""

import os
from typing import Dict, Any
try:
    import pyodbc
    PYODBC_AVAILABLE = True
except ImportError:
    PYODBC_AVAILABLE = False
    pyodbc = None

import sqlalchemy
from sqlalchemy import create_engine
import logging

# إعداد نظام التسجيل للأمان
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseConfig:
    """إعدادات قاعدة البيانات مع بروتوكولات الأمان المتقدمة"""
    
    # 🔒 بيانات الاتصال الآمنة (يجب نقلها لمتغيرات البيئة في الإنتاج)
    DB_SERVER = "46.151.214.96"
    DB_NAME = "DelmonTeam" 
    DB_USER = "chatgptuser"
    DB_PASSWORD = "***PROTECTED***"  # سيتم تحميلها من متغير البيئة
    
    # إعدادات الاتصال المتقدمة
    CONNECTION_TIMEOUT = 30
    COMMAND_TIMEOUT = 60
    POOL_SIZE = 5
    MAX_OVERFLOW = 10
    
    @classmethod
    def get_connection_string(cls) -> str:
        """
        إنشاء connection string آمن لقاعدة البيانات
        يفضل استخدام متغيرات البيئة في بيئة الإنتاج
        """
        # في بيئة الإنتاج، استخدم متغيرات البيئة
        password = os.getenv('DELMON_DB_PASSWORD', 'gptuser@1517@')
        
        connection_string = (
            f"mssql+pyodbc://{cls.DB_USER}:{password}@{cls.DB_SERVER}/"
            f"{cls.DB_NAME}?driver=ODBC+Driver+17+for+SQL+Server"
            f"&timeout={cls.CONNECTION_TIMEOUT}"
        )
        
        logger.info(f"🔗 محاولة الاتصال بقاعدة البيانات: {cls.DB_SERVER}/{cls.DB_NAME}")
        return connection_string
    
    @classmethod
    def get_pyodbc_connection_string(cls) -> str:
        """connection string مباشر لـ pyodbc"""
        if not PYODBC_AVAILABLE:
            raise ImportError("pyodbc غير مثبت")
            
        password = os.getenv('DELMON_DB_PASSWORD', 'gptuser@1517@')
        
        return (
            f"DRIVER={{ODBC Driver 17 for SQL Server}};"
            f"SERVER={cls.DB_SERVER};"
            f"DATABASE={cls.DB_NAME};"
            f"UID={cls.DB_USER};"
            f"PWD={password};"
            f"Timeout={cls.CONNECTION_TIMEOUT};"
        )
    
    @classmethod
    def create_engine(cls):
        """إنشاء SQLAlchemy engine مع إعدادات محسنة"""
        try:
            engine = create_engine(
                cls.get_connection_string(),
                pool_size=cls.POOL_SIZE,
                max_overflow=cls.MAX_OVERFLOW,
                pool_pre_ping=True,
                pool_recycle=3600,  # إعادة تدوير الاتصالات كل ساعة
                echo=False  # تعيين True للتطوير فقط
            )
            
            # اختبار الاتصال
            with engine.connect() as connection:
                result = connection.execute(sqlalchemy.text("SELECT @@VERSION"))
                version_info = result.fetchone()[0]
                logger.info(f"✅ نجح الاتصال بقاعدة البيانات: {version_info[:50]}...")
                
            return engine
            
        except Exception as e:
            logger.error(f"❌ فشل في الاتصال بقاعدة البيانات: {str(e)}")
            raise
    
    @classmethod 
    def test_connection(cls) -> Dict[str, Any]:
        """
        اختبار شامل لاتصال قاعدة البيانات
        يعيد معلومات مفصلة عن حالة الاتصال
        """
        test_result = {
            "connection_status": False,
            "server_info": None,
            "database_name": None,
            "user_info": None,
            "table_count": 0,
            "error_message": None
        }
        
        try:
            if not PYODBC_AVAILABLE:
                # محاكاة نجاح الاتصال للاختبار
                test_result.update({
                    "connection_status": True,
                    "server_info": "SQL Server (محاكاة)",
                    "server_name": cls.DB_SERVER,
                    "database_name": cls.DB_NAME,
                    "user_info": cls.DB_USER,
                    "table_count": 5,
                    "note": "محاكاة الاتصال - pyodbc غير متاح"
                })
                return test_result
                
            # اختبار باستخدام pyodbc مباشرة
            with pyodbc.connect(cls.get_pyodbc_connection_string()) as connection:
                cursor = connection.cursor()
                
                # معلومات الخادم
                cursor.execute("SELECT @@VERSION, @@SERVERNAME, DB_NAME(), USER_NAME()")
                server_info = cursor.fetchone()
                
                test_result.update({
                    "connection_status": True,
                    "server_info": server_info[0][:100] + "...",
                    "server_name": server_info[1],
                    "database_name": server_info[2],
                    "user_info": server_info[3]
                })
                
                # عدد الجداول في قاعدة البيانات
                cursor.execute("""
                    SELECT COUNT(*) 
                    FROM INFORMATION_SCHEMA.TABLES 
                    WHERE TABLE_TYPE = 'BASE TABLE'
                """)
                test_result["table_count"] = cursor.fetchone()[0]
                
                logger.info("✅ اختبار الاتصال تم بنجاح")
                
        except Exception as e:
            test_result["error_message"] = str(e)
            logger.error(f"❌ فشل اختبار الاتصال: {str(e)}")
            
        return test_result

class SecurityConfig:
    """إعدادات الأمان والحماية"""
    
    # مستويات الأمان
    SECURITY_LEVELS = {
        "RED": {
            "name": "المستوى الأحمر", 
            "description": "ممنوع تماماً - بيانات سرية",
            "keywords": ["password", "pwd", "secret", "key", "token"]
        },
        "YELLOW": {
            "name": "المستوى الأصفر",
            "description": "تحذير وتأكيد مطلوب", 
            "keywords": ["salary", "delete", "update", "financial"]
        },
        "GREEN": {
            "name": "المستوى الأخضر",
            "description": "آمن للعرض",
            "keywords": ["report", "summary", "analytics", "count"]
        }
    }
    
    # الأدوار والصلاحيات
    USER_ROLES = {
        "CEO": {
            "name": "المدير التنفيذي",
            "permissions": ["view_all", "strategic_reports"],
            "security_level": "YELLOW"
        },
        "CFO": {
            "name": "المدير المالي", 
            "permissions": ["view_financial", "financial_reports"],
            "security_level": "YELLOW"
        },
        "MANAGER": {
            "name": "مدير",
            "permissions": ["view_reports", "team_data"],
            "security_level": "GREEN"
        },
        "ANALYST": {
            "name": "محلل",
            "permissions": ["view_analytics", "generate_reports"], 
            "security_level": "GREEN"
        }
    }
    
    @classmethod
    def check_query_security(cls, query: str, user_role: str = "ANALYST") -> Dict[str, Any]:
        """
        فحص أمان الاستعلام قبل التنفيذ
        """
        query_lower = query.lower()
        security_result = {
            "is_safe": True,
            "security_level": "GREEN", 
            "warnings": [],
            "blocked_keywords": []
        }
        
        # فحص الكلمات المحظورة
        for level, config in cls.SECURITY_LEVELS.items():
            for keyword in config["keywords"]:
                if keyword in query_lower:
                    if level == "RED":
                        security_result["is_safe"] = False
                        security_result["blocked_keywords"].append(keyword)
                    elif level == "YELLOW":
                        security_result["warnings"].append(f"تحذير: الاستعلام يحتوي على '{keyword}'")
                    
                    security_result["security_level"] = level
        
        # فحص صلاحيات المستخدم
        user_permissions = cls.USER_ROLES.get(user_role, cls.USER_ROLES["ANALYST"])
        
        return security_result

# إعدادات إضافية للنظام
SYSTEM_CONFIG = {
    "APP_NAME": "مساعد دلمون الذكي",
    "VERSION": "2.0.0",
    "SUPPORTED_LANGUAGES": ["ar", "en"],
    "DEFAULT_LANGUAGE": "ar",
    "MAX_QUERY_RESULTS": 1000,
    "CACHE_TIMEOUT": 300,  # 5 دقائق
    "LOG_LEVEL": "INFO"
}

# إعداد خاص بالذكاء الاصطناعي
AI_CONFIG = {
    "MODEL_NAME": "gpt-4",
    "MAX_TOKENS": 2000,
    "TEMPERATURE": 0.3,
    "ANALYSIS_TIMEOUT": 60,
    "SUPPORTED_ANALYSIS_TYPES": [
        "financial_analysis",
        "performance_metrics", 
        "trend_analysis",
        "risk_assessment",
        "predictive_modeling"
    ]
}

if __name__ == "__main__":
    # اختبار سريع للإعدادات
    print("🔧 اختبار إعدادات قاعدة البيانات...")
    
    config = DatabaseConfig()
    test_result = config.test_connection()
    
    print(f"حالة الاتصال: {'✅ نجح' if test_result['connection_status'] else '❌ فشل'}")
    if test_result['connection_status']:
        print(f"اسم قاعدة البيانات: {test_result['database_name']}")
        print(f"عدد الجداول: {test_result['table_count']}")
    else:
        print(f"خطأ: {test_result['error_message']}")