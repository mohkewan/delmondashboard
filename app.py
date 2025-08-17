"""
🤖 مساعد دلمون الذكي - التطبيق الرئيسي
نظام ذكاء اصطناعي متقدم للتحليل المالي والإداري مع حماية البيانات
"""

import os
import sys
from datetime import datetime
import logging
from flask import Flask, request, jsonify, render_template, session
from flask_cors import CORS
import traceback

# إضافة مسار المشروع لـ Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backend.services.delmon_ai_assistant import DelmonAIAssistant, AnalysisRequest, AnalysisType
from backend.security.advanced_security import SecurityManager, OperationType, UserRole
from backend.config.database_config import DatabaseConfig, SYSTEM_CONFIG, AI_CONFIG

# إعداد نظام التسجيل
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('delmon_ai.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# إنشاء تطبيق Flask
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'delmon-ai-secret-key-2024')
app.config['PERMANENT_SESSION_LIFETIME'] = 3600 * 8  # 8 ساعات

# تمكين CORS للتطوير
CORS(app, origins=["http://localhost:*", "http://127.0.0.1:*"])

# المتغيرات العامة للنظام
ai_assistant = None
security_manager = None

def initialize_system():
    """تهيئة النظام وجميع المكونات"""
    global ai_assistant, security_manager
    
    try:
        logger.info("🚀 بدء تهيئة مساعد دلمون الذكي...")
        
        # تهيئة مدير الأمان
        security_manager = SecurityManager()
        logger.info("✅ تم تهيئة مدير الأمان")
        
        # تهيئة مساعد الذكاء الاصطناعي
        ai_assistant = DelmonAIAssistant()
        logger.info("✅ تم تهيئة مساعد الذكاء الاصطناعي")
        
        logger.info("🎉 تم تهيئة النظام بنجاح!")
        return True
        
    except Exception as e:
        logger.error(f"❌ فشل في تهيئة النظام: {str(e)}")
        logger.error(traceback.format_exc())
        return False

def get_client_ip():
    """الحصول على عنوان IP الحقيقي للعميل"""
    if request.headers.getlist("X-Forwarded-For"):
        return request.headers.getlist("X-Forwarded-For")[0]
    return request.remote_addr

def require_auth(f):
    """ديكوريتر للتحقق من المصادقة"""
    from functools import wraps
    
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.headers.get('Authorization')
        if token and token.startswith('Bearer '):
            token = token[7:]  # إزالة 'Bearer '
        
        if not token:
            return jsonify({
                "error": "🔒 رمز المصادقة مطلوب",
                "authenticated": False
            }), 401
        
        # التحقق من صحة الرمز المميز
        auth_result = security_manager.authorize_operation(
            token, 
            OperationType.READ, 
            "general", 
            {"ip_address": get_client_ip()}
        )
        
        if not auth_result["authorized"]:
            return jsonify({
                "error": "🚫 رمز مصادقة غير صالح",
                "authenticated": False,
                "warnings": auth_result["warnings"]
            }), 403
        
        # إضافة بيانات المستخدم للطلب
        request.user_data = auth_result["user_data"]
        return f(*args, **kwargs)
    
    return decorated_function

# 🏠 الصفحة الرئيسية
@app.route('/')
def home():
    """الصفحة الرئيسية لمساعد دلمون الذكي"""
    return render_template('index.html', 
                         app_name=SYSTEM_CONFIG['APP_NAME'],
                         version=SYSTEM_CONFIG['VERSION'])

# 🔐 تسجيل الدخول
@app.route('/api/auth/login', methods=['POST'])
def login():
    """تسجيل الدخول والمصادقة"""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({
                "success": False,
                "error": "📝 اسم المستخدم وكلمة المرور مطلوبان"
            }), 400
        
        # محاولة المصادقة
        auth_result = security_manager.authenticate_user(
            username, 
            password, 
            get_client_ip()
        )
        
        if auth_result["success"]:
            # حفظ بيانات الجلسة
            session['user_id'] = auth_result['user_id']
            session['role'] = auth_result['role']
            session['login_time'] = datetime.now().isoformat()
            
            logger.info(f"✅ تم تسجيل دخول المستخدم: {username}")
            
            return jsonify({
                "success": True,
                "message": "🎉 تم تسجيل الدخول بنجاح",
                "user_id": auth_result['user_id'],
                "role": auth_result['role'],
                "token": auth_result['token'],
                "expires_at": auth_result['expires_at']
            })
        else:
            return jsonify({
                "success": False,
                "error": "❌ بيانات الدخول غير صحيحة",
                "warnings": auth_result.get("warnings", [])
            }), 401
            
    except Exception as e:
        logger.error(f"خطأ في تسجيل الدخول: {str(e)}")
        return jsonify({
            "success": False,
            "error": "🔧 خطأ في النظام"
        }), 500

# 🔓 تسجيل الخروج
@app.route('/api/auth/logout', methods=['POST'])
@require_auth
def logout():
    """تسجيل الخروج"""
    user_id = getattr(request, 'user_data', {}).get('user_id', 'unknown')
    session.clear()
    
    logger.info(f"📤 تم تسجيل خروج المستخدم: {user_id}")
    
    return jsonify({
        "success": True,
        "message": "👋 تم تسجيل الخروج بنجاح"
    })

# 📊 نظرة عامة على قاعدة البيانات
@app.route('/api/database/overview', methods=['GET'])
@require_auth
def database_overview():
    """الحصول على نظرة عامة على قاعدة البيانات"""
    try:
        user_data = request.user_data
        
        # التحقق من الصلاحيات
        auth_result = security_manager.authorize_operation(
            request.headers.get('Authorization')[7:], 
            OperationType.READ, 
            "database_info", 
            {"ip_address": get_client_ip()}
        )
        
        if not auth_result["authorized"]:
            return jsonify({
                "success": False,
                "error": "🚫 غير مخول لعرض معلومات قاعدة البيانات"
            }), 403
        
        overview = ai_assistant.get_database_overview()
        
        return jsonify({
            "success": True,
            "data": overview,
            "user_role": user_data['role'].value,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"خطأ في نظرة عامة قاعدة البيانات: {str(e)}")
        return jsonify({
            "success": False,
            "error": "🔧 خطأ في جلب معلومات قاعدة البيانات"
        }), 500

# 🧠 تحليل ذكي
@app.route('/api/ai/analyze', methods=['POST'])
@require_auth
def ai_analyze():
    """تحليل ذكي للاستعلامات"""
    try:
        data = request.get_json()
        query = data.get('query')
        analysis_type = data.get('analysis_type', 'financial_analysis')
        
        if not query:
            return jsonify({
                "success": False,
                "error": "📝 الاستعلام مطلوب"
            }), 400
        
        user_data = request.user_data
        user_role = UserRole(user_data['role'].value)
        
        # فحص أمان الاستعلام
        threat_scan = security_manager.scan_query_for_threats(query, user_role)
        
        if not threat_scan["is_safe"]:
            return jsonify({
                "success": False,
                "error": "🚫 استعلام محظور لأسباب أمنية",
                "threats": threat_scan["threats_detected"],
                "recommendations": threat_scan["recommendations"]
            }), 403
        
        # إنشاء طلب التحليل
        analysis_request = AnalysisRequest(
            query=query,
            analysis_type=AnalysisType(analysis_type),
            user_role=user_data['role'].value,
            language=data.get('language', 'ar'),
            max_results=min(data.get('max_results', 100), 1000)  # حد أقصى للأمان
        )
        
        # تنفيذ التحليل
        result = ai_assistant.analyze_query(analysis_request)
        
        # تحويل DataFrame إلى dictionary للإرسال
        response_data = {
            "success": result.success,
            "summary": result.summary,
            "insights": result.insights,
            "recommendations": result.recommendations,
            "security_warnings": result.security_warnings,
            "threat_analysis": {
                "risk_score": threat_scan["risk_score"],
                "recommendations": threat_scan["recommendations"]
            },
            "timestamp": datetime.now().isoformat()
        }
        
        if result.data is not None and not result.data.empty:
            # تحويل البيانات إلى تنسيق JSON-friendly
            response_data["data"] = {
                "columns": result.data.columns.tolist(),
                "rows": result.data.head(100).to_dict('records'),  # أول 100 سجل فقط
                "total_rows": len(result.data)
            }
        
        if result.error_message:
            response_data["error"] = result.error_message
        
        logger.info(f"📊 تحليل ناجح للمستخدم: {user_data['user_id']}")
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"خطأ في التحليل الذكي: {str(e)}")
        return jsonify({
            "success": False,
            "error": "🔧 خطأ في التحليل الذكي"
        }), 500

# 📋 التقارير المعدة مسبقاً
@app.route('/api/reports/predefined', methods=['GET'])
@require_auth
def get_predefined_reports():
    """قائمة التقارير المعدة مسبقاً"""
    try:
        reports = ai_assistant.get_predefined_reports()
        
        return jsonify({
            "success": True,
            "reports": reports,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"خطأ في جلب التقارير المعدة: {str(e)}")
        return jsonify({
            "success": False,
            "error": "🔧 خطأ في جلب التقارير"
        }), 500

# 📊 إنشاء تقرير معد مسبقاً
@app.route('/api/reports/generate/<report_type>', methods=['GET'])
@require_auth
def generate_predefined_report(report_type):
    """إنشاء تقرير معد مسبقاً"""
    try:
        user_data = request.user_data
        
        result = ai_assistant.generate_predefined_report(report_type)
        
        response_data = {
            "success": result.success,
            "summary": result.summary,
            "insights": result.insights,
            "recommendations": result.recommendations,
            "report_type": report_type,
            "generated_by": user_data['user_id'],
            "timestamp": datetime.now().isoformat()
        }
        
        if result.error_message:
            response_data["error"] = result.error_message
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"خطأ في إنشاء التقرير: {str(e)}")
        return jsonify({
            "success": False,
            "error": "🔧 خطأ في إنشاء التقرير"
        }), 500

# 🛡️ تقرير الأمان
@app.route('/api/security/report', methods=['GET'])
@require_auth
def security_report():
    """تقرير الأمان (للمديرين فقط)"""
    try:
        user_data = request.user_data
        user_role = UserRole(user_data['role'].value)
        
        # التحقق من صلاحية الوصول لتقارير الأمان
        if user_role not in [UserRole.SUPER_ADMIN, UserRole.CEO]:
            return jsonify({
                "success": False,
                "error": "🚫 غير مخول لعرض تقارير الأمان"
            }), 403
        
        days = request.args.get('days', 7, type=int)
        report = security_manager.get_security_report(days)
        
        return jsonify({
            "success": True,
            "security_report": report,
            "generated_by": user_data['user_id'],
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"خطأ في تقرير الأمان: {str(e)}")
        return jsonify({
            "success": False,
            "error": "🔧 خطأ في إنشاء تقرير الأمان"
        }), 500

# 🔍 اختبار اتصال قاعدة البيانات
@app.route('/api/database/test', methods=['GET'])
@require_auth
def test_database_connection():
    """اختبار اتصال قاعدة البيانات"""
    try:
        user_data = request.user_data
        user_role = UserRole(user_data['role'].value)
        
        # صلاحية المديرين فقط
        if user_role not in [UserRole.SUPER_ADMIN, UserRole.CEO]:
            return jsonify({
                "success": False,
                "error": "🚫 غير مخول لاختبار قاعدة البيانات"
            }), 403
        
        db_config = DatabaseConfig()
        test_result = db_config.test_connection()
        
        return jsonify({
            "success": True,
            "database_test": test_result,
            "tested_by": user_data['user_id'],
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"خطأ في اختبار قاعدة البيانات: {str(e)}")
        return jsonify({
            "success": False,
            "error": "🔧 خطأ في اختبار قاعدة البيانات"
        }), 500

# 💡 معلومات النظام
@app.route('/api/system/info', methods=['GET'])
def system_info():
    """معلومات عامة عن النظام"""
    return jsonify({
        "app_name": SYSTEM_CONFIG['APP_NAME'],
        "version": SYSTEM_CONFIG['VERSION'],
        "supported_languages": SYSTEM_CONFIG['SUPPORTED_LANGUAGES'],
        "ai_model": AI_CONFIG['MODEL_NAME'],
        "max_tokens": AI_CONFIG['MAX_TOKENS'],
        "supported_analysis": AI_CONFIG['SUPPORTED_ANALYSIS_TYPES'],
        "status": "active",
        "timestamp": datetime.now().isoformat()
    })

# ❌ معالج الأخطاء العام
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "error": "🔍 الصفحة المطلوبة غير موجودة",
        "status_code": 404
    }), 404

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"خطأ داخلي في الخادم: {str(error)}")
    return jsonify({
        "error": "🔧 خطأ داخلي في الخادم",
        "status_code": 500
    }), 500

# 🏃‍♂️ تشغيل التطبيق
if __name__ == '__main__':
    print("""
    🤖 مساعد دلمون الذكي - نظام التحليل المالي والإداري المتقدم
    ================================================================
    
    🏢 شركة: دلمون تيم
    🔧 النسخة: 2.0.0
    🛡️ الأمان: متقدم ومتعدد المستويات
    🧠 الذكاء الاصطناعي: GPT-4 مع تحليل مالي متخصص
    
    ✨ الميزات الرئيسية:
    • تحليل مالي وإداري ذكي
    • حماية البيانات الحساسة
    • تقارير تفاعلية ومؤشرات أداء
    • واجهة عربية متقدمة
    • نظام أمان متعدد المستويات
    
    ================================================================
    """)
    
    # تهيئة النظام
    if initialize_system():
        print("🚀 النظام جاهز للعمل!")
        print("📱 الوصول للنظام: http://localhost:5000")
        print("📚 واجهة API: http://localhost:5000/api/")
        print("🛡️ تسجيل الدخول مطلوب للوصول للميزات المتقدمة")
        
        # تشغيل التطبيق
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=True,
            threaded=True
        )
    else:
        print("❌ فشل في تهيئة النظام - راجع السجلات للتفاصيل")
        sys.exit(1)