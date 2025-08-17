"""
🤖 مساعد دلمون الذكي - النسخة الكاملة مع قاعدة البيانات الفعلية
متصل بقاعدة البيانات: 46.151.214.96/DelmonTeam
"""

import os
import sys
import json
import traceback
from datetime import datetime
import logging
from flask import Flask, request, jsonify, render_template, session
from flask_cors import CORS

# إضافة مسار المشروع
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

try:
    from backend.services.delmon_ai_assistant import DelmonAIAssistant, AnalysisRequest, AnalysisType
    from backend.security.advanced_security import SecurityManager, OperationType, UserRole
    from backend.config.database_config import DatabaseConfig, SYSTEM_CONFIG, AI_CONFIG
    AI_COMPONENTS_AVAILABLE = True
except Exception as e:
    print(f"⚠️ تحذير: بعض مكونات الذكاء الاصطناعي غير متاحة: {str(e)}")
    AI_COMPONENTS_AVAILABLE = False

# إعداد نظام التسجيل
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# إنشاء تطبيق Flask
app = Flask(__name__, template_folder='frontend/templates')
app.config['SECRET_KEY'] = 'delmon-real-db-secret-key'
app.config['PERMANENT_SESSION_LIFETIME'] = 3600 * 8

# تمكين CORS
CORS(app, origins=["*"])

# المتغيرات العامة للنظام
ai_assistant = None
security_manager = None
db_config = None

def initialize_system():
    """تهيئة النظام مع قاعدة البيانات الفعلية"""
    global ai_assistant, security_manager, db_config
    
    try:
        logger.info("🚀 بدء تهيئة النظام مع قاعدة البيانات الفعلية...")
        
        # تهيئة إعدادات قاعدة البيانات
        db_config = DatabaseConfig()
        
        # اختبار الاتصال
        test_result = db_config.test_connection()
        if test_result['connection_status']:
            logger.info(f"✅ نجح الاتصال بقاعدة البيانات: {test_result['database_name']}")
            logger.info(f"📊 عدد الجداول: {test_result['table_count']}")
        else:
            logger.error(f"❌ فشل الاتصال بقاعدة البيانات: {test_result.get('error_message')}")
            return False
        
        # تهيئة مدير الأمان
        if AI_COMPONENTS_AVAILABLE:
            security_manager = SecurityManager()
            logger.info("✅ تم تهيئة مدير الأمان")
            
            # تهيئة المساعد الذكي
            ai_assistant = DelmonAIAssistant()
            logger.info("✅ تم تهيئة المساعد الذكي")
        else:
            logger.warning("⚠️ تم تخطي مكونات الذكاء الاصطناعي")
        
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

# 🏠 الصفحة الرئيسية
@app.route('/')
def home():
    """الصفحة الرئيسية"""
    return render_template('index.html', 
                         app_name="مساعد دلمون الذكي - قاعدة البيانات الفعلية",
                         version="2.0.0")

# 🔐 تسجيل الدخول
@app.route('/api/auth/login', methods=['POST'])
def login():
    """تسجيل الدخول مع التحقق من قاعدة البيانات"""
    try:
        data = request.get_json()
        username = data.get('username', '')
        password = data.get('password', '')
        
        if not username or not password:
            return jsonify({
                "success": False,
                "error": "📝 اسم المستخدم وكلمة المرور مطلوبان"
            }), 400
        
        # إذا كانت مكونات الأمان متاحة، استخدمها
        if security_manager:
            auth_result = security_manager.authenticate_user(
                username, password, get_client_ip()
            )
            
            if auth_result["success"]:
                session['user_id'] = auth_result['user_id']
                session['role'] = auth_result['role']
                session['login_time'] = datetime.now().isoformat()
                
                return jsonify({
                    "success": True,
                    "message": f"🎉 مرحباً {auth_result['user_id']}! تم الاتصال بقاعدة البيانات الفعلية",
                    "user_id": auth_result['user_id'],
                    "role": auth_result['role'],
                    "token": auth_result['token'],
                    "database_status": "متصل بقاعدة البيانات الفعلية"
                })
            else:
                return jsonify({
                    "success": False,
                    "error": "❌ بيانات الدخول غير صحيحة",
                    "warnings": auth_result.get("warnings", [])
                }), 401
        else:
            # تسجيل دخول بسيط بدون مكونات الأمان
            demo_users = ["admin", "ceo", "analyst", "manager"]
            if username in demo_users and len(password) >= 6:
                return jsonify({
                    "success": True,
                    "message": f"🎉 مرحباً {username}! متصل بقاعدة البيانات الفعلية",
                    "user_id": username,
                    "role": "ANALYST",
                    "token": f"simple_token_{username}_{datetime.now().timestamp()}",
                    "database_status": "متصل بقاعدة البيانات الفعلية"
                })
            else:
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

# 📊 نظرة عامة على قاعدة البيانات الفعلية
@app.route('/api/database/overview', methods=['GET'])
def database_overview():
    """الحصول على نظرة عامة من قاعدة البيانات الفعلية"""
    try:
        auth_header = request.headers.get('Authorization', '')
        if not auth_header:
            return jsonify({"success": False, "error": "🔒 رمز المصادقة مطلوب"}), 401
        
        if not db_config:
            return jsonify({"success": False, "error": "❌ قاعدة البيانات غير متاحة"}), 500
        
        # الحصول على معلومات قاعدة البيانات الفعلية
        try:
            import pyodbc
            
            connection_string = db_config.get_pyodbc_connection_string()
            
            with pyodbc.connect(connection_string, timeout=30) as connection:
                cursor = connection.cursor()
                
                # الحصول على قائمة الجداول
                cursor.execute("""
                    SELECT 
                        t.TABLE_NAME,
                        (SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME = t.TABLE_NAME) as COLUMN_COUNT,
                        t.TABLE_TYPE
                    FROM INFORMATION_SCHEMA.TABLES t 
                    WHERE t.TABLE_SCHEMA = 'dbo' AND t.TABLE_TYPE = 'BASE TABLE'
                    ORDER BY t.TABLE_NAME
                """)
                
                tables = []
                for row in cursor.fetchall():
                    tables.append({
                        "name": row.TABLE_NAME,
                        "columns_count": row.COLUMN_COUNT,
                        "table_type": row.TABLE_TYPE
                    })
                
                # معلومات الخادم
                cursor.execute("SELECT @@VERSION, @@SERVERNAME, DB_NAME(), USER_NAME()")
                server_info = cursor.fetchone()
                
                overview = {
                    "database_name": server_info[2],
                    "server_name": server_info[1],
                    "server_info": server_info[0][:100] + "...",
                    "user_name": server_info[3],
                    "total_tables": len(tables),
                    "tables_summary": tables,
                    "connection_status": "✅ متصل بقاعدة البيانات الفعلية",
                    "server_ip": db_config.DB_SERVER,
                    "key_insights": [
                        f"🗄️ قاعدة البيانات تحتوي على {len(tables)} جدول",
                        f"🌐 متصل بالخادم: {db_config.DB_SERVER}",
                        f"👤 المستخدم: {server_info[3]}",
                        "📊 جميع البيانات مسحوبة من قاعدة البيانات الفعلية"
                    ]
                }
                
                return jsonify({
                    "success": True,
                    "data": overview,
                    "timestamp": datetime.now().isoformat(),
                    "source": "قاعدة البيانات الفعلية"
                })
                
        except Exception as db_error:
            logger.error(f"Database error: {str(db_error)}")
            return jsonify({
                "success": False,
                "error": f"❌ خطأ في الاتصال بقاعدة البيانات: {str(db_error)}",
                "details": "تأكد من إعدادات الاتصال والشبكة"
            }), 500
        
    except Exception as e:
        logger.error(f"Overview error: {str(e)}")
        return jsonify({
            "success": False,
            "error": "🔧 خطأ في جلب معلومات قاعدة البيانات"
        }), 500

# 📋 عرض بيانات جدول معين
@app.route('/api/database/table/<table_name>', methods=['GET'])
def get_table_data(table_name):
    """عرض بيانات جدول معين من قاعدة البيانات الفعلية"""
    try:
        auth_header = request.headers.get('Authorization', '')
        if not auth_header:
            return jsonify({"success": False, "error": "🔒 رمز المصادقة مطلوب"}), 401
        
        limit = request.args.get('limit', 20, type=int)
        limit = min(limit, 100)  # حد أقصى 100 سجل للأمان
        
        if not db_config:
            return jsonify({"success": False, "error": "❌ قاعدة البيانات غير متاحة"}), 500
        
        try:
            import pyodbc
            
            connection_string = db_config.get_pyodbc_connection_string()
            
            with pyodbc.connect(connection_string, timeout=30) as connection:
                cursor = connection.cursor()
                
                # التحقق من وجود الجدول
                cursor.execute("""
                    SELECT COUNT(*) FROM INFORMATION_SCHEMA.TABLES 
                    WHERE TABLE_NAME = ? AND TABLE_SCHEMA = 'dbo'
                """, table_name)
                
                if cursor.fetchone()[0] == 0:
                    return jsonify({
                        "success": False,
                        "error": f"❌ الجدول '{table_name}' غير موجود"
                    }), 404
                
                # الحصول على معلومات الأعمدة
                cursor.execute("""
                    SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE, COLUMN_DEFAULT
                    FROM INFORMATION_SCHEMA.COLUMNS 
                    WHERE TABLE_NAME = ? AND TABLE_SCHEMA = 'dbo'
                    ORDER BY ORDINAL_POSITION
                """, table_name)
                
                columns_info = []
                columns = []
                for row in cursor.fetchall():
                    columns.append(row.COLUMN_NAME)
                    columns_info.append({
                        "name": row.COLUMN_NAME,
                        "type": row.DATA_TYPE,
                        "nullable": row.IS_NULLABLE == "YES",
                        "default": row.COLUMN_DEFAULT
                    })
                
                # الحصول على البيانات
                cursor.execute(f"SELECT TOP {limit} * FROM [{table_name}]")
                
                rows = []
                for row in cursor.fetchall():
                    row_dict = {}
                    for i, column in enumerate(columns):
                        value = row[i]
                        # تحويل التواريخ والقيم الخاصة إلى نصوص
                        if value is None:
                            row_dict[column] = None
                        elif hasattr(value, 'isoformat'):  # datetime objects
                            row_dict[column] = value.isoformat()
                        else:
                            row_dict[column] = str(value)
                    rows.append(row_dict)
                
                # عدد السجلات الإجمالي
                cursor.execute(f"SELECT COUNT(*) FROM [{table_name}]")
                total_rows = cursor.fetchone()[0]
                
                return jsonify({
                    "success": True,
                    "table_name": table_name,
                    "columns": columns,
                    "columns_info": columns_info,
                    "rows": rows,
                    "displayed_rows": len(rows),
                    "total_rows": total_rows,
                    "timestamp": datetime.now().isoformat(),
                    "source": "قاعدة البيانات الفعلية"
                })
                
        except Exception as db_error:
            logger.error(f"Table data error: {str(db_error)}")
            return jsonify({
                "success": False,
                "error": f"❌ خطأ في جلب بيانات الجدول: {str(db_error)}"
            }), 500
        
    except Exception as e:
        logger.error(f"Table data error: {str(e)}")
        return jsonify({
            "success": False,
            "error": "🔧 خطأ في جلب بيانات الجدول"
        }), 500

# 🧠 تحليل ذكي للبيانات الفعلية
@app.route('/api/ai/analyze', methods=['POST'])
def ai_analyze():
    """تحليل ذكي للبيانات من قاعدة البيانات الفعلية"""
    try:
        auth_header = request.headers.get('Authorization', '')
        if not auth_header:
            return jsonify({"success": False, "error": "🔒 رمز المصادقة مطلوب"}), 401
        
        data = request.get_json()
        query = data.get('query', '')
        analysis_type = data.get('analysis_type', 'financial_analysis')
        
        if not query.strip():
            return jsonify({
                "success": False,
                "error": "📝 الاستعلام مطلوب"
            }), 400
        
        if not db_config:
            return jsonify({
                "success": False,
                "error": "❌ قاعدة البيانات غير متاحة"
            }), 500
        
        # إذا كان المساعد الذكي متاح
        if ai_assistant:
            try:
                request_obj = AnalysisRequest(
                    query=query,
                    analysis_type=AnalysisType(analysis_type),
                    user_role="ANALYST",
                    language='ar',
                    max_results=100
                )
                
                result = ai_assistant.analyze_query(request_obj)
                
                if result.success:
                    response_data = {
                        "success": True,
                        "summary": result.summary,
                        "insights": result.insights,
                        "recommendations": result.recommendations,
                        "security_warnings": result.security_warnings,
                        "timestamp": datetime.now().isoformat(),
                        "source": "قاعدة البيانات الفعلية + AI",
                        "analysis_type": analysis_type,
                        "query": query
                    }
                    
                    if result.data is not None and not result.data.empty:
                        response_data["data"] = {
                            "columns": result.data.columns.tolist(),
                            "rows": result.data.head(50).to_dict('records'),
                            "total_rows": len(result.data)
                        }
                    
                    return jsonify(response_data)
                else:
                    return jsonify({
                        "success": False,
                        "error": result.error_message or "❌ فشل في التحليل"
                    }), 400
                    
            except Exception as ai_error:
                logger.error(f"AI analysis error: {str(ai_error)}")
                # التراجع للتحليل البسيط
        
        # تحليل بسيط بدون AI
        try:
            import pyodbc
            
            connection_string = db_config.get_pyodbc_connection_string()
            
            with pyodbc.connect(connection_string, timeout=30) as connection:
                cursor = connection.cursor()
                
                # تحليل بسيط بناءً على نوع الاستعلام
                if 'جداول' in query or 'tables' in query.lower():
                    cursor.execute("""
                        SELECT COUNT(*) as table_count FROM INFORMATION_SCHEMA.TABLES 
                        WHERE TABLE_SCHEMA = 'dbo' AND TABLE_TYPE = 'BASE TABLE'
                    """)
                    table_count = cursor.fetchone()[0]
                    
                    insights = [
                        f"📊 قاعدة البيانات تحتوي على {table_count} جدول",
                        "🗄️ جميع الجداول متاحة للاستعلام",
                        "✅ الاتصال بقاعدة البيانات نشط"
                    ]
                    
                elif 'أعمدة' in query or 'columns' in query.lower():
                    cursor.execute("""
                        SELECT COUNT(*) as column_count FROM INFORMATION_SCHEMA.COLUMNS 
                        WHERE TABLE_SCHEMA = 'dbo'
                    """)
                    column_count = cursor.fetchone()[0]
                    
                    insights = [
                        f"📋 إجمالي الأعمدة في قاعدة البيانات: {column_count}",
                        "🔍 يمكن استعلام أي عمود متاح",
                        "📊 البيانات منظمة في هيكل جدولي"
                    ]
                    
                else:
                    # تحليل عام لقاعدة البيانات
                    cursor.execute("SELECT DB_NAME(), @@SERVERNAME, @@VERSION")
                    db_info = cursor.fetchone()
                    
                    insights = [
                        f"🗄️ قاعدة البيانات: {db_info[0]}",
                        f"🌐 الخادم: {db_info[1]}",
                        "✅ الاتصال نشط ومتاح للاستعلامات",
                        "📊 يمكن إجراء تحليلات مخصصة على البيانات"
                    ]
                
                return jsonify({
                    "success": True,
                    "insights": insights,
                    "recommendations": [
                        "🔍 جرب استعلامات أكثر تحديداً للحصول على تحليل أعمق",
                        "📊 استخدم أسماء الجداول للوصول لبيانات محددة",
                        "💡 النظام متصل بقاعدة البيانات الفعلية"
                    ],
                    "summary": {
                        "data_overview": {"source": "قاعدة البيانات الفعلية"},
                        "query_type": "تحليل عام"
                    },
                    "timestamp": datetime.now().isoformat(),
                    "source": "قاعدة البيانات الفعلية",
                    "note": "تحليل أساسي - لتحليل متقدم يمكن تفعيل مكونات الذكاء الاصطناعي"
                })
                
        except Exception as db_error:
            logger.error(f"Database analysis error: {str(db_error)}")
            return jsonify({
                "success": False,
                "error": f"❌ خطأ في تحليل البيانات: {str(db_error)}"
            }), 500
        
    except Exception as e:
        logger.error(f"Analysis error: {str(e)}")
        return jsonify({
            "success": False,
            "error": "🔧 خطأ في التحليل"
        }), 500

# 💡 معلومات النظام مع حالة قاعدة البيانات
@app.route('/api/system/info', methods=['GET'])
def system_info():
    """معلومات النظام مع حالة قاعدة البيانات"""
    
    # اختبار حالة قاعدة البيانات
    db_status = "غير متصل"
    db_info = {}
    
    if db_config:
        try:
            test_result = db_config.test_connection()
            if test_result['connection_status']:
                db_status = "متصل وجاهز"
                db_info = {
                    "server": db_config.DB_SERVER,
                    "database": test_result.get('database_name', 'DelmonTeam'),
                    "tables_count": test_result.get('table_count', 0),
                    "user": test_result.get('user_info', 'chatgptuser')
                }
            else:
                db_status = f"خطأ في الاتصال: {test_result.get('error_message', 'غير محدد')}"
        except Exception as e:
            db_status = f"خطأ: {str(e)}"
    
    return jsonify({
        "app_name": "مساعد دلمون الذكي - قاعدة البيانات الفعلية",
        "version": "2.0.0",
        "mode": "production_database",
        "database_status": db_status,
        "database_info": db_info,
        "ai_components": AI_COMPONENTS_AVAILABLE,
        "features": [
            "🗄️ اتصال مباشر بقاعدة البيانات",
            "📊 استعلامات فورية على البيانات الحقيقية",
            "🛡️ نظام أمان متقدم" if AI_COMPONENTS_AVAILABLE else "🔒 أمان أساسي",
            "🧠 تحليل ذكي" if AI_COMPONENTS_AVAILABLE else "📋 تحليل أساسي",
            "🌐 واجهة عربية تفاعلية"
        ],
        "status": "active",
        "timestamp": datetime.now().isoformat()
    })

# 🏥 فحص الحالة مع قاعدة البيانات
@app.route('/health', methods=['GET'])
def health_check():
    """فحص شامل لحالة النظام وقاعدة البيانات"""
    
    health_status = {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "2.0.0",
        "components": {
            "web_server": "running",
            "database": "unknown",
            "ai_components": "available" if AI_COMPONENTS_AVAILABLE else "unavailable"
        }
    }
    
    # فحص قاعدة البيانات
    if db_config:
        try:
            test_result = db_config.test_connection()
            if test_result['connection_status']:
                health_status["components"]["database"] = "connected"
                health_status["database_info"] = {
                    "server": db_config.DB_SERVER,
                    "database": test_result.get('database_name'),
                    "tables": test_result.get('table_count')
                }
            else:
                health_status["components"]["database"] = "connection_failed"
                health_status["status"] = "degraded"
        except Exception as e:
            health_status["components"]["database"] = f"error: {str(e)}"
            health_status["status"] = "degraded"
    else:
        health_status["components"]["database"] = "not_configured"
        health_status["status"] = "degraded"
    
    status_code = 200 if health_status["status"] == "healthy" else 503
    return jsonify(health_status), status_code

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
    🤖 مساعد دلمون الذكي - النسخة الكاملة مع قاعدة البيانات الفعلية
    ================================================================
    
    🏢 شركة: دلمون تيم
    🔧 النسخة: 2.0.0 (قاعدة بيانات فعلية)
    🌐 الخادم: 46.151.214.96
    🗄️ قاعدة البيانات: DelmonTeam
    👤 المستخدم: chatgptuser
    
    ✨ الميزات المتاحة:
    • 🗄️ اتصال مباشر بقاعدة البيانات الفعلية
    • 📊 استعلامات فورية على البيانات الحقيقية
    • 🧠 تحليل ذكي للبيانات (إذا كانت المكونات متاحة)
    • 🛡️ نظام أمان متقدم
    • 🌐 واجهة عربية تفاعلية
    
    🔐 حسابات الاختبار:
    • admin / admin123 (أو أي مستخدم مع كلمة مرور 6+ أحرف)
    
    📱 الوصول للنظام: http://localhost:5000
    🏥 فحص الحالة: http://localhost:5000/health
    ================================================================
    """)
    
    # تهيئة النظام
    if initialize_system():
        print("🚀 النظام جاهز للعمل مع قاعدة البيانات الفعلية!")
        print("📊 يمكنك الآن الوصول للبيانات الحقيقية من قاعدة البيانات")
        
        # تشغيل التطبيق
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=True,
            threaded=True
        )
    else:
        print("❌ فشل في تهيئة النظام - راجع السجلات للتفاصيل")
        print("💡 تأكد من:")
        print("   • اتصال الشبكة بالخادم 46.151.214.96")
        print("   • صحة بيانات الاتصال")
        print("   • توفر مكتبة pyodbc")
        sys.exit(1)