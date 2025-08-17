#!/usr/bin/env python3
"""
🤖 مساعد دلمون الذكي - الإصدار الحقيقي مع قاعدة البيانات
Real Delmon Smart Assistant with Actual Database Connection
"""

import os
import sys
import json
import traceback
from datetime import datetime, timedelta
import logging
import pyodbc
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
app.config['SECRET_KEY'] = 'delmon-real-production-secret-key'
app.config['PERMANENT_SESSION_LIFETIME'] = 3600 * 8

# تمكين CORS
CORS(app, origins=["*"])

class DelmonDatabaseManager:
    """مدير قاعدة البيانات الحقيقي لشركة دلمون"""
    
    def __init__(self):
        self.server = "46.151.214.96"
        self.database = "DelmonTeam"
        self.username = "chatgptuser"
        self.password = "gptuser@1517@"
        self.port = 1433
        self.connection_string = f"DRIVER={{FreeTDS}};SERVER={self.server};PORT={self.port};DATABASE={self.database};UID={self.username};PWD={self.password};TDS_Version=8.0;"
        self._connection = None
        
    def get_connection(self):
        """الحصول على اتصال بقاعدة البيانات"""
        try:
            if self._connection is None or self._connection.closed:
                self._connection = pyodbc.connect(self.connection_string, timeout=30)
            return self._connection
        except Exception as e:
            logger.error(f"فشل في الاتصال بقاعدة البيانات: {e}")
            raise
    
    def execute_query(self, query, params=None):
        """تنفيذ استعلام وإرجاع النتائج"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            # إذا كان الاستعلام SELECT، إرجاع النتائج
            if query.strip().upper().startswith('SELECT'):
                columns = [desc[0] for desc in cursor.description]
                rows = cursor.fetchall()
                return {
                    'success': True,
                    'columns': columns,
                    'data': [dict(zip(columns, [str(val) if val is not None else None for val in row])) for row in rows],
                    'row_count': len(rows)
                }
            else:
                conn.commit()
                return {'success': True, 'message': 'تم تنفيذ الاستعلام بنجاح'}
                
        except Exception as e:
            logger.error(f"خطأ في تنفيذ الاستعلام: {e}")
            return {'success': False, 'error': str(e)}
    
    def get_table_info(self, table_name):
        """الحصول على معلومات جدول محدد"""
        query = f"""
        SELECT 
            COLUMN_NAME,
            DATA_TYPE,
            IS_NULLABLE,
            COLUMN_DEFAULT,
            CHARACTER_MAXIMUM_LENGTH
        FROM INFORMATION_SCHEMA.COLUMNS 
        WHERE TABLE_NAME = '{table_name}'
        ORDER BY ORDINAL_POSITION
        """
        return self.execute_query(query)
    
    def get_employees_summary(self):
        """ملخص الموظفين"""
        query = """
        SELECT 
            COUNT(*) as total_employees,
            COUNT(CASE WHEN DepId IS NOT NULL THEN 1 END) as employees_with_dept
        FROM dbo.Employees
        """
        return self.execute_query(query)
    
    def get_departments_summary(self):
        """ملخص الأقسام"""
        query = """
        SELECT 
            d.Name as department_name,
            COUNT(e.Id) as employee_count
        FROM dbo.Department d
        LEFT JOIN dbo.Employees e ON d.Id = e.DepId
        GROUP BY d.Id, d.Name
        ORDER BY employee_count DESC
        """
        return self.execute_query(query)
    
    def get_invoices_summary(self):
        """ملخص الفواتير"""
        query = """
        SELECT 
            COUNT(*) as total_invoices,
            COUNT(CASE WHEN CostumerID IS NOT NULL THEN 1 END) as invoices_with_customer,
            COUNT(CASE WHEN ProjectId IS NOT NULL THEN 1 END) as invoices_with_project
        FROM dbo.Invoice
        """
        return self.execute_query(query)
    
    def get_customers_summary(self):
        """ملخص العملاء"""
        query = """
        SELECT 
            COUNT(*) as total_customers,
            COUNT(CASE WHEN telnum IS NOT NULL AND telnum != '' THEN 1 END) as customers_with_phone
        FROM dbo.Customers
        """
        return self.execute_query(query)
    
    def get_attendance_summary(self):
        """ملخص الحضور"""
        query = """
        SELECT 
            COUNT(*) as total_attendance_records,
            COUNT(DISTINCT EmployeeID) as employees_with_attendance,
            MIN(WorkDay) as earliest_record,
            MAX(WorkDay) as latest_record
        FROM dbo.Attendance
        WHERE WorkDay IS NOT NULL
        """
        return self.execute_query(query)
    
    def get_transactions_summary(self):
        """ملخص المعاملات المالية"""
        query = """
        SELECT 
            COUNT(*) as total_transactions,
            COUNT(DISTINCT AccountID) as unique_accounts,
            COUNT(CASE WHEN Debit > 0 THEN 1 END) as debit_transactions,
            COUNT(CASE WHEN Credit > 0 THEN 1 END) as credit_transactions
        FROM dbo.Transactions
        """
        return self.execute_query(query)
    
    def get_recent_activity(self, limit=10):
        """آخر الأنشطة في النظام"""
        # نحاول الحصول على آخر المعاملات
        query = f"""
        SELECT TOP {limit}
            'معاملة مالية' as activity_type,
            CAST(CreatedOn as VARCHAR) as activity_date,
            CONCAT('معاملة رقم ', Id) as description
        FROM dbo.Transactions
        WHERE CreatedOn IS NOT NULL
        ORDER BY CreatedOn DESC
        """
        return self.execute_query(query)

# إنشاء مدير قاعدة البيانات
db_manager = DelmonDatabaseManager()

class DelmonAIAssistant:
    """المساعد الذكي لتحليل البيانات المالية والإدارية"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        
    def analyze_financial_data(self, query_text):
        """تحليل البيانات المالية بناءً على الاستفسار"""
        try:
            analysis = {
                'query': query_text,
                'timestamp': datetime.now().isoformat(),
                'insights': [],
                'data_summary': {},
                'recommendations': []
            }
            
            # تحليل الموظفين
            if 'موظف' in query_text or 'employee' in query_text.lower():
                emp_data = self.db_manager.get_employees_summary()
                if emp_data['success']:
                    total = emp_data['data'][0]['total_employees']
                    analysis['data_summary']['employees'] = {
                        'total': total,
                        'description': f'إجمالي عدد الموظفين: {total}'
                    }
                    analysis['insights'].append(f"يوجد {total} موظف في النظام")
            
            # تحليل الأقسام
            if 'قسم' in query_text or 'department' in query_text.lower():
                dept_data = self.db_manager.get_departments_summary()
                if dept_data['success']:
                    departments = dept_data['data']
                    analysis['data_summary']['departments'] = departments
                    analysis['insights'].append(f"يوجد {len(departments)} قسم في الشركة")
                    
                    if departments:
                        largest_dept = max(departments, key=lambda x: int(x['employee_count']))
                        analysis['insights'].append(f"أكبر قسم هو '{largest_dept['department_name']}' بـ {largest_dept['employee_count']} موظف")
            
            # تحليل الفواتير
            if 'فاتورة' in query_text or 'invoice' in query_text.lower():
                inv_data = self.db_manager.get_invoices_summary()
                if inv_data['success']:
                    total_inv = inv_data['data'][0]['total_invoices']
                    analysis['data_summary']['invoices'] = {
                        'total': total_inv,
                        'description': f'إجمالي عدد الفواتير: {total_inv}'
                    }
                    analysis['insights'].append(f"يوجد {total_inv} فاتورة في النظام")
            
            # تحليل العملاء
            if 'عميل' in query_text or 'customer' in query_text.lower():
                cust_data = self.db_manager.get_customers_summary()
                if cust_data['success']:
                    total_cust = cust_data['data'][0]['total_customers']
                    analysis['data_summary']['customers'] = {
                        'total': total_cust,
                        'description': f'إجمالي عدد العملاء: {total_cust}'
                    }
                    analysis['insights'].append(f"يوجد {total_cust} عميل في النظام")
            
            # تحليل الحضور
            if 'حضور' in query_text or 'attendance' in query_text.lower():
                att_data = self.db_manager.get_attendance_summary()
                if att_data['success']:
                    total_att = att_data['data'][0]['total_attendance_records']
                    emp_with_att = att_data['data'][0]['employees_with_attendance']
                    analysis['data_summary']['attendance'] = {
                        'total_records': total_att,
                        'employees_count': emp_with_att,
                        'description': f'سجلات الحضور: {total_att}, موظفين بحضور: {emp_with_att}'
                    }
                    analysis['insights'].append(f"{total_att} سجل حضور لـ {emp_with_att} موظف")
            
            # تحليل المعاملات المالية
            if 'معاملة' in query_text or 'transaction' in query_text.lower() or 'مالي' in query_text:
                trans_data = self.db_manager.get_transactions_summary()
                if trans_data['success']:
                    total_trans = trans_data['data'][0]['total_transactions']
                    unique_acc = trans_data['data'][0]['unique_accounts']
                    analysis['data_summary']['transactions'] = {
                        'total': total_trans,
                        'accounts': unique_acc,
                        'description': f'المعاملات المالية: {total_trans}, حسابات: {unique_acc}'
                    }
                    analysis['insights'].append(f"{total_trans} معاملة مالية على {unique_acc} حساب")
            
            # إضافة توصيات عامة
            analysis['recommendations'] = [
                "يمكن تحسين كفاءة النظام من خلال تحليل أنماط الحضور",
                "مراجعة دورية للفواتير والمعاملات المالية مطلوبة",
                "تحديث بيانات العملاء والموظفين بانتظام"
            ]
            
            return analysis
            
        except Exception as e:
            logger.error(f"خطأ في تحليل البيانات: {e}")
            return {
                'query': query_text,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }

# إنشاء المساعد الذكي
ai_assistant = DelmonAIAssistant(db_manager)

@app.route('/')
def home():
    """الصفحة الرئيسية"""
    return render_template('index.html')

@app.route('/api/database/status')
def database_status():
    """حالة قاعدة البيانات"""
    try:
        # اختبار الاتصال
        result = db_manager.execute_query("SELECT @@VERSION, DB_NAME()")
        if result['success']:
            return jsonify({
                'connected': True,
                'database': db_manager.database,
                'server': db_manager.server,
                'version': result['data'][0] if result['data'] else 'غير محدد',
                'tables_count': 295,  # من الاستكشاف السابق
                'message': 'متصل بقاعدة البيانات الحقيقية'
            })
        else:
            return jsonify({
                'connected': False,
                'error': result['error'],
                'message': 'فشل في الاتصال بقاعدة البيانات'
            })
    except Exception as e:
        return jsonify({
            'connected': False,
            'error': str(e),
            'message': 'خطأ في اختبار الاتصال'
        })

@app.route('/api/tables')
def get_tables():
    """قائمة الجداول المتاحة"""
    try:
        query = """
        SELECT TABLE_NAME, 
               (SELECT COUNT(*) FROM sys.objects WHERE name = TABLE_NAME AND type = 'U') as record_count
        FROM INFORMATION_SCHEMA.TABLES 
        WHERE TABLE_TYPE = 'BASE TABLE'
        ORDER BY TABLE_NAME
        """
        result = db_manager.execute_query(query)
        
        if result['success']:
            return jsonify({
                'success': True,
                'tables': result['data'],
                'total_count': len(result['data'])
            })
        else:
            return jsonify({
                'success': False,
                'error': result['error']
            })
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/api/table/<table_name>')
def get_table_info(table_name):
    """معلومات جدول محدد"""
    try:
        # الحصول على معلومات الأعمدة
        columns_info = db_manager.get_table_info(table_name)
        
        # الحصول على عدد السجلات
        count_query = f"SELECT COUNT(*) as record_count FROM dbo.{table_name}"
        count_result = db_manager.execute_query(count_query)
        
        # الحصول على عينة من البيانات
        sample_query = f"SELECT TOP 5 * FROM dbo.{table_name}"
        sample_result = db_manager.execute_query(sample_query)
        
        return jsonify({
            'success': True,
            'table_name': table_name,
            'columns': columns_info['data'] if columns_info['success'] else [],
            'record_count': count_result['data'][0]['record_count'] if count_result['success'] else 0,
            'sample_data': sample_result['data'] if sample_result['success'] else []
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/api/dashboard/summary')
def dashboard_summary():
    """ملخص لوحة المعلومات"""
    try:
        summary = {}
        
        # ملخص الموظفين
        emp_data = db_manager.get_employees_summary()
        if emp_data['success']:
            summary['employees'] = emp_data['data'][0]
        
        # ملخص العملاء
        cust_data = db_manager.get_customers_summary()
        if cust_data['success']:
            summary['customers'] = cust_data['data'][0]
        
        # ملخص الفواتير
        inv_data = db_manager.get_invoices_summary()
        if inv_data['success']:
            summary['invoices'] = inv_data['data'][0]
        
        # ملخص المعاملات
        trans_data = db_manager.get_transactions_summary()
        if trans_data['success']:
            summary['transactions'] = trans_data['data'][0]
        
        # ملخص الحضور
        att_data = db_manager.get_attendance_summary()
        if att_data['success']:
            summary['attendance'] = att_data['data'][0]
        
        return jsonify({
            'success': True,
            'summary': summary,
            'generated_at': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

# Authentication endpoints
@app.route('/api/auth/login', methods=['POST'])
def login():
    """تسجيل الدخول"""
    try:
        data = request.get_json()
        username = data.get('username', '')
        password = data.get('password', '')
        
        # Demo users for testing (in production, check against database)
        demo_users = {
            'admin': {'password': 'admin123', 'role': 'مدير عام', 'level': 'red'},
            'manager': {'password': 'manager123', 'role': 'مدير', 'level': 'yellow'},
            'user': {'password': 'user123', 'role': 'موظف', 'level': 'green'}
        }
        
        if username in demo_users and demo_users[username]['password'] == password:
            session['user'] = {
                'username': username,
                'role': demo_users[username]['role'],
                'level': demo_users[username]['level'],
                'login_time': datetime.now().isoformat()
            }
            
            return jsonify({
                'success': True,
                'message': 'تم تسجيل الدخول بنجاح',
                'user': session['user']
            })
        else:
            return jsonify({
                'success': False,
                'error': 'اسم المستخدم أو كلمة المرور غير صحيحة'
            })
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/api/auth/logout', methods=['POST'])
def logout():
    """تسجيل الخروج"""
    session.clear()
    return jsonify({
        'success': True,
        'message': 'تم تسجيل الخروج بنجاح'
    })

@app.route('/api/auth/status')
def auth_status():
    """حالة المصادقة"""
    if 'user' in session:
        return jsonify({
            'authenticated': True,
            'user': session['user']
        })
    else:
        return jsonify({
            'authenticated': False
        })

@app.route('/api/ai/analyze', methods=['POST'])
def ai_analyze():
    """تحليل البيانات بالذكاء الاصطناعي"""
    try:
        data = request.get_json()
        query = data.get('query', '')
        
        if not query:
            return jsonify({
                'success': False,
                'error': 'يرجى إدخال استفسار للتحليل'
            })
        
        # تحليل البيانات
        analysis = ai_assistant.analyze_financial_data(query)
        
        return jsonify({
            'success': True,
            'analysis': analysis
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/api/sql/execute', methods=['POST'])
def execute_sql():
    """تنفيذ استعلام SQL مخصص"""
    try:
        data = request.get_json()
        query = data.get('query', '')
        
        if not query:
            return jsonify({
                'success': False,
                'error': 'يرجى إدخال استعلام SQL'
            })
        
        # فلترة الاستعلامات الخطيرة
        dangerous_keywords = ['DROP', 'DELETE', 'UPDATE', 'INSERT', 'ALTER', 'CREATE']
        query_upper = query.upper()
        
        for keyword in dangerous_keywords:
            if keyword in query_upper:
                return jsonify({
                    'success': False,
                    'error': f'الاستعلامات التي تحتوي على {keyword} غير مسموحة لأسباب أمنية'
                })
        
        # تنفيذ الاستعلام
        result = db_manager.execute_query(query)
        
        return jsonify({
            'success': result['success'],
            'data': result.get('data', []),
            'columns': result.get('columns', []),
            'row_count': result.get('row_count', 0),
            'error': result.get('error')
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

if __name__ == '__main__':
    try:
        logger.info("🚀 بدء تشغيل مساعد دلمون الذكي مع قاعدة البيانات الحقيقية...")
        
        # اختبار الاتصال عند بدء التشغيل
        test_result = db_manager.execute_query("SELECT @@VERSION")
        if test_result['success']:
            logger.info("✅ تم الاتصال بقاعدة البيانات بنجاح!")
        else:
            logger.error(f"❌ فشل في الاتصال بقاعدة البيانات: {test_result['error']}")
        
        app.run(host='0.0.0.0', port=3001, debug=False)
        
    except Exception as e:
        logger.error(f"💥 خطأ في بدء التطبيق: {e}")
        traceback.print_exc()