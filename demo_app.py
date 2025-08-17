"""
🤖 مساعد دلمون الذكي - النسخة التجريبية
نسخة مبسطة للعرض والاختبار بدون الحاجة لاتصال قاعدة بيانات
"""

import os
import sys
import json
from datetime import datetime
import logging
from flask import Flask, request, jsonify, render_template, session
from flask_cors import CORS

# إعداد نظام التسجيل
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# إنشاء تطبيق Flask
app = Flask(__name__, template_folder='frontend/templates')
app.config['SECRET_KEY'] = 'delmon-demo-secret-key'
app.config['PERMANENT_SESSION_LIFETIME'] = 3600 * 8  # 8 ساعات

# تمكين CORS
CORS(app, origins=["*"])

# بيانات تجريبية للنظام
DEMO_DATA = {
    "app_name": "مساعد دلمون الذكي",
    "version": "2.0.0",
    "database_info": {
        "server": "46.151.214.96",
        "database": "DelmonTeam",
        "status": "متاح للاتصال",
        "tables": [
            {"name": "Employees", "columns": 15, "description": "بيانات الموظفين"},
            {"name": "Sales", "columns": 8, "description": "بيانات المبيعات"},
            {"name": "Customers", "columns": 12, "description": "بيانات العملاء"},
            {"name": "Products", "columns": 10, "description": "بيانات المنتجات"},
            {"name": "Financial", "columns": 20, "description": "البيانات المالية"},
        ]
    },
    "users": {
        "admin": {
            "password": "admin123",
            "role": "SUPER_ADMIN",
            "name": "مدير النظام"
        },
        "ceo": {
            "password": "ceo123", 
            "role": "CEO",
            "name": "المدير التنفيذي"
        },
        "analyst": {
            "password": "analyst123",
            "role": "ANALYST", 
            "name": "المحلل المالي"
        }
    }
}

def create_demo_token(user_data):
    """إنشاء رمز تجريبي للمصادقة"""
    import base64
    token_data = {
        "user_id": user_data["name"],
        "role": user_data["role"],
        "timestamp": datetime.now().isoformat()
    }
    return base64.b64encode(json.dumps(token_data).encode()).decode()

def verify_demo_token(token):
    """التحقق من الرمز التجريبي"""
    try:
        import base64
        token_data = json.loads(base64.b64decode(token).decode())
        return token_data
    except:
        return None

# 🏠 الصفحة الرئيسية
@app.route('/')
def home():
    """الصفحة الرئيسية"""
    return render_template('index.html', 
                         app_name=DEMO_DATA['app_name'],
                         version=DEMO_DATA['version'])

# 🔐 تسجيل الدخول
@app.route('/api/auth/login', methods=['POST'])
def login():
    """تسجيل الدخول التجريبي"""
    try:
        data = request.get_json()
        username = data.get('username', '')
        password = data.get('password', '')
        
        if username in DEMO_DATA['users']:
            user_data = DEMO_DATA['users'][username]
            if user_data['password'] == password:
                token = create_demo_token(user_data)
                
                return jsonify({
                    "success": True,
                    "message": f"🎉 مرحباً {user_data['name']}! تم تسجيل الدخول بنجاح",
                    "user_id": user_data['name'],
                    "role": user_data['role'],
                    "token": token,
                    "expires_at": datetime.now().isoformat()
                })
        
        return jsonify({
            "success": False,
            "error": "❌ بيانات الدخول غير صحيحة"
        }), 401
        
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return jsonify({
            "success": False,
            "error": "🔧 خطأ في النظام"
        }), 500

# 🔓 تسجيل الخروج
@app.route('/api/auth/logout', methods=['POST'])
def logout():
    """تسجيل الخروج"""
    session.clear()
    return jsonify({
        "success": True,
        "message": "👋 تم تسجيل الخروج بنجاح"
    })

# 📊 نظرة عامة على قاعدة البيانات
@app.route('/api/database/overview', methods=['GET'])
def database_overview():
    """معلومات قاعدة البيانات التجريبية"""
    try:
        auth_header = request.headers.get('Authorization', '')
        if not auth_header.startswith('Bearer '):
            return jsonify({"success": False, "error": "🔒 رمز المصادقة مطلوب"}), 401
        
        token = auth_header[7:]
        user_data = verify_demo_token(token)
        
        if not user_data:
            return jsonify({"success": False, "error": "🚫 رمز مصادقة غير صالح"}), 403
        
        overview = {
            "database_name": DEMO_DATA['database_info']['database'],
            "server": DEMO_DATA['database_info']['server'], 
            "total_tables": len(DEMO_DATA['database_info']['tables']),
            "tables_summary": DEMO_DATA['database_info']['tables'],
            "key_insights": [
                f"🏦 قاعدة البيانات تحتوي على {len(DEMO_DATA['database_info']['tables'])} جداول رئيسية",
                "📊 البيانات المالية متاحة للتحليل المتقدم",
                "👥 بيانات العملاء والموظفين محمية بنظام أمان متعدد المستويات"
            ],
            "status": "متاح - نسخة تجريبية"
        }
        
        return jsonify({
            "success": True,
            "data": overview,
            "user_role": user_data['role'],
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Database overview error: {str(e)}")
        return jsonify({
            "success": False,
            "error": "🔧 خطأ في جلب معلومات قاعدة البيانات"
        }), 500

# 🧠 تحليل ذكي تجريبي
@app.route('/api/ai/analyze', methods=['POST'])
def ai_analyze():
    """تحليل ذكي تجريبي"""
    try:
        auth_header = request.headers.get('Authorization', '')
        if not auth_header.startswith('Bearer '):
            return jsonify({"success": False, "error": "🔒 رمز المصادقة مطلوب"}), 401
        
        token = auth_header[7:]
        user_data = verify_demo_token(token)
        
        if not user_data:
            return jsonify({"success": False, "error": "🚫 رمز مصادقة غير صالح"}), 403
        
        data = request.get_json()
        query = data.get('query', '')
        analysis_type = data.get('analysis_type', 'financial_analysis')
        
        # محاكاة التحليل الذكي
        demo_analysis = {
            "summary": {
                "data_overview": {
                    "rows": 1250,
                    "columns": 15,
                    "columns_list": ["التاريخ", "المبلغ", "النوع", "العميل", "المنتج"]
                },
                "data_quality": {
                    "quality_score": 95,
                    "missing_percentage": 2.1,
                    "issues": []
                }
            },
            "insights": [
                "📊 تم تحليل 1,250 سجل مالي بنجاح",
                "📈 نمو في الإيرادات بنسبة 12% مقارنة بالشهر الماضي", 
                "🎯 أفضل 3 منتجات تحقق 65% من إجمالي الأرباح",
                "👥 العملاء الجدد يمثلون 23% من المبيعات",
                "⚡ كفاءة العمليات تحسنت بنسبة 8%"
            ],
            "recommendations": [
                "💰 التركيز على المنتجات الأكثر ربحية",
                "📊 تحسين استراتيجية جذب العملاء الجدد",
                "🎯 مراقبة التدفق النقدي بشكل أسبوعي",
                "📈 توسيع الاستثمار في القطاعات النامية"
            ],
            "security_warnings": [],
            "threat_analysis": {
                "risk_score": 15,
                "recommendations": ["الاستعلام آمن للتحليل"]
            }
        }
        
        # بيانات تجريبية للجدول
        demo_data = {
            "columns": ["التاريخ", "المنتج", "المبيعات", "الربح"],
            "rows": [
                {"التاريخ": "2024-01-15", "المنتج": "منتج أ", "المبيعات": 15000, "الربح": 4500},
                {"التاريخ": "2024-01-16", "المنتج": "منتج ب", "المبيعات": 12000, "الربح": 3600},
                {"التاريخ": "2024-01-17", "المنتج": "منتج ج", "المبيعات": 18000, "الربح": 5400},
                {"التاريخ": "2024-01-18", "المنتج": "منتج أ", "المبيعات": 16500, "الربح": 4950},
                {"التاريخ": "2024-01-19", "المنتج": "منتج ب", "المبيعات": 14000, "الربح": 4200}
            ],
            "total_rows": 1250
        }
        
        response_data = {
            "success": True,
            **demo_analysis,
            "data": demo_data,
            "analysis_type": analysis_type,
            "query": query,
            "timestamp": datetime.now().isoformat(),
            "note": "هذه بيانات تجريبية للعرض - في النسخة الكاملة سيتم الاتصال بقاعدة البيانات الفعلية"
        }
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"AI analysis error: {str(e)}")
        return jsonify({
            "success": False,
            "error": "🔧 خطأ في التحليل الذكي"
        }), 500

# 📋 التقارير المعدة مسبقاً
@app.route('/api/reports/predefined', methods=['GET'])
def get_predefined_reports():
    """التقارير المعدة مسبقاً"""
    reports = {
        "database_overview": "نظرة عامة على قاعدة البيانات", 
        "financial_summary": "الملخص المالي الشهري",
        "sales_analysis": "تحليل المبيعات",
        "customer_insights": "رؤى العملاء",
        "performance_metrics": "مؤشرات الأداء"
    }
    
    return jsonify({
        "success": True,
        "reports": reports,
        "timestamp": datetime.now().isoformat()
    })

# 🛡️ تقرير الأمان (تجريبي)
@app.route('/api/security/report', methods=['GET'])
def security_report():
    """تقرير الأمان التجريبي"""
    try:
        auth_header = request.headers.get('Authorization', '')
        if not auth_header.startswith('Bearer '):
            return jsonify({"success": False, "error": "🔒 رمز المصادقة مطلوب"}), 401
        
        token = auth_header[7:]
        user_data = verify_demo_token(token)
        
        if not user_data or user_data['role'] not in ['SUPER_ADMIN', 'CEO']:
            return jsonify({
                "success": False,
                "error": "🚫 غير مخول لعرض تقارير الأمان"
            }), 403
        
        security_report_data = {
            "period_days": 7,
            "total_events": 156,
            "successful_events": 142,
            "failed_events": 14,
            "high_risk_events": 2,
            "blocked_ips": 0,
            "most_active_users": {
                "المحلل المالي": 45,
                "مدير المبيعات": 32,
                "المدير التنفيذي": 28
            },
            "security_recommendations": [
                "✅ النظام آمن - لا توجد تهديدات عالية",
                "📊 نشاط طبيعي للمستخدمين",
                "🔒 جميع عمليات الدخول مخولة"
            ]
        }
        
        return jsonify({
            "success": True,
            "security_report": security_report_data,
            "generated_by": user_data['user_id'],
            "timestamp": datetime.now().isoformat(),
            "note": "تقرير أمان تجريبي - في النسخة الكاملة يتم عرض البيانات الفعلية"
        })
        
    except Exception as e:
        logger.error(f"Security report error: {str(e)}")
        return jsonify({
            "success": False,
            "error": "🔧 خطأ في إنشاء تقرير الأمان"
        }), 500

# 💡 معلومات النظام
@app.route('/api/system/info', methods=['GET'])
def system_info():
    """معلومات النظام"""
    return jsonify({
        "app_name": DEMO_DATA['app_name'],
        "version": DEMO_DATA['version'],
        "mode": "demo",
        "database_server": DEMO_DATA['database_info']['server'],
        "database_name": DEMO_DATA['database_info']['database'],
        "supported_languages": ["ar", "en"],
        "features": [
            "🧠 تحليل ذكي متقدم",
            "🛡️ أمان متعدد المستويات", 
            "📊 تقارير تفاعلية",
            "🔍 استعلامات ذكية",
            "📈 مؤشرات أداء"
        ],
        "status": "active",
        "timestamp": datetime.now().isoformat(),
        "note": "نسخة تجريبية - للحصول على النسخة الكاملة يرجى التواصل مع فريق التطوير"
    })

# 🏥 فحص حالة النظام
@app.route('/health', methods=['GET'])
def health_check():
    """فحص حالة النظام"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": DEMO_DATA['version'],
        "mode": "demo"
    })

# ❌ معالجة الأخطاء
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "error": "🔍 الصفحة المطلوبة غير موجودة",
        "status_code": 404
    }), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        "error": "🔧 خطأ داخلي في الخادم",
        "status_code": 500
    }), 500

if __name__ == '__main__':
    print("""
    🤖 مساعد دلمون الذكي - النسخة التجريبية
    ================================================
    
    🏢 شركة: دلمون تيم
    🔧 النسخة: 2.0.0 (تجريبية)
    🌐 الخادم: 46.151.214.96
    🗄️ قاعدة البيانات: DelmonTeam
    
    ✨ الميزات المتاحة:
    • واجهة تفاعلية عربية
    • تحليل ذكي تجريبي
    • نظام أمان متقدم
    • تقارير ومؤشرات أداء
    
    🔐 حسابات تجريبية:
    • مدير عام: admin / admin123
    • مدير تنفيذي: ceo / ceo123  
    • محلل: analyst / analyst123
    
    📱 الوصول للنظام: http://localhost:5000
    ================================================
    """)
    
    # تشغيل التطبيق
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        threaded=True
    )