#!/usr/bin/env python3
"""
🧪 سكريبت اختبار شامل لمساعد دلمون الذكي
اختبارات شاملة للنظام والوظائف الأساسية
"""

import os
import sys
import json
import time
import requests
from pathlib import Path
import unittest
from datetime import datetime

# إضافة مسار المشروع
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

class DelmonAITestSuite:
    """مجموعة اختبارات شاملة لمساعد دلمون الذكي"""
    
    def __init__(self, base_url="http://localhost:5000"):
        self.base_url = base_url
        self.auth_token = None
        self.test_results = {
            "passed": 0,
            "failed": 0,
            "errors": [],
            "start_time": datetime.now(),
            "tests": {}
        }
    
    def print_header(self):
        """طباعة رأس الاختبار"""
        print("""
╔══════════════════════════════════════════════════════════════╗
║                    🧪 اختبار مساعد دلمون الذكي                ║
║                                                              ║
║  اختبارات شاملة للنظام والوظائف الأساسية                    ║
╚══════════════════════════════════════════════════════════════╝
        """)
    
    def log_test(self, test_name, success, message="", details=None):
        """تسجيل نتيجة الاختبار"""
        status = "✅ نجح" if success else "❌ فشل"
        print(f"{status} {test_name}: {message}")
        
        if success:
            self.test_results["passed"] += 1
        else:
            self.test_results["failed"] += 1
            self.test_results["errors"].append({
                "test": test_name,
                "message": message,
                "details": details
            })
        
        self.test_results["tests"][test_name] = {
            "success": success,
            "message": message,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
    
    def test_system_requirements(self):
        """اختبار متطلبات النظام"""
        print("\n🔍 اختبار متطلبات النظام...")
        
        # اختبار Python
        try:
            python_version = sys.version_info
            if python_version.major >= 3 and python_version.minor >= 8:
                self.log_test("Python Version", True, f"Python {python_version.major}.{python_version.minor}")
            else:
                self.log_test("Python Version", False, f"Python {python_version.major}.{python_version.minor} (يتطلب 3.8+)")
        except Exception as e:
            self.log_test("Python Version", False, str(e))
        
        # اختبار الملفات المطلوبة
        required_files = [
            'app.py',
            'requirements.txt',
            'backend/config/database_config.py',
            'backend/services/delmon_ai_assistant.py',
            'backend/security/advanced_security.py',
            'frontend/templates/index.html'
        ]
        
        for file_path in required_files:
            full_path = project_root / file_path
            if full_path.exists():
                self.log_test(f"File: {file_path}", True, "موجود")
            else:
                self.log_test(f"File: {file_path}", False, "غير موجود")
    
    def test_database_connection(self):
        """اختبار اتصال قاعدة البيانات"""
        print("\n🗄️ اختبار اتصال قاعدة البيانات...")
        
        try:
            from backend.config.database_config import DatabaseConfig
            
            config = DatabaseConfig()
            test_result = config.test_connection()
            
            if test_result['connection_status']:
                self.log_test("Database Connection", True, 
                            f"متصل - {test_result['database_name']} ({test_result['table_count']} جدول)")
            else:
                self.log_test("Database Connection", False, 
                            test_result.get('error_message', 'خطأ غير محدد'))
                
        except Exception as e:
            self.log_test("Database Connection", False, str(e))
    
    def test_security_system(self):
        """اختبار نظام الأمان"""
        print("\n🛡️ اختبار نظام الأمان...")
        
        try:
            from backend.security.advanced_security import SecurityManager, UserRole, OperationType
            
            security_manager = SecurityManager()
            
            # اختبار المصادقة
            auth_result = security_manager.authenticate_user("admin", "admin123", "127.0.0.1")
            
            if auth_result["success"]:
                self.log_test("Security Authentication", True, "مصادقة ناجحة")
                
                # اختبار التخويل
                token = auth_result["token"]
                auth_check = security_manager.authorize_operation(
                    token, OperationType.READ, "general", {"ip_address": "127.0.0.1"}
                )
                
                if auth_check["authorized"]:
                    self.log_test("Security Authorization", True, "تخويل ناجح")
                else:
                    self.log_test("Security Authorization", False, "فشل التخويل")
            else:
                self.log_test("Security Authentication", False, "فشل المصادقة")
            
            # اختبار فحص التهديدات
            threat_scan = security_manager.scan_query_for_threats(
                "SELECT * FROM users", UserRole.ANALYST
            )
            
            self.log_test("Threat Detection", True, f"مخاطر: {threat_scan['risk_score']}")
            
        except Exception as e:
            self.log_test("Security System", False, str(e))
    
    def test_ai_assistant(self):
        """اختبار مساعد الذكاء الاصطناعي"""
        print("\n🤖 اختبار مساعد الذكاء الاصطناعي...")
        
        try:
            from backend.services.delmon_ai_assistant import DelmonAIAssistant, AnalysisRequest, AnalysisType
            
            assistant = DelmonAIAssistant()
            
            # اختبار نظرة عامة على قاعدة البيانات
            overview = assistant.get_database_overview()
            
            if overview and overview.get('total_tables', 0) > 0:
                self.log_test("AI Database Overview", True, 
                            f"{overview['total_tables']} جدول")
            else:
                self.log_test("AI Database Overview", False, "لا توجد جداول")
            
            # اختبار التحليل الذكي (محاكاة)
            try:
                request = AnalysisRequest(
                    query="نظرة عامة على البيانات",
                    analysis_type=AnalysisType.FINANCIAL,
                    user_role="ANALYST"
                )
                
                result = assistant.analyze_query(request)
                
                if result.success:
                    self.log_test("AI Analysis", True, "تحليل ناجح")
                else:
                    self.log_test("AI Analysis", False, result.error_message or "فشل التحليل")
                    
            except Exception as e:
                self.log_test("AI Analysis", False, str(e))
                
        except Exception as e:
            self.log_test("AI Assistant", False, str(e))
    
    def test_web_server(self):
        """اختبار خادم الويب"""
        print("\n🌐 اختبار خادم الويب...")
        
        try:
            # اختبار الصفحة الرئيسية
            response = requests.get(f"{self.base_url}/", timeout=10)
            
            if response.status_code == 200:
                self.log_test("Web Server Response", True, f"الحالة: {response.status_code}")
            else:
                self.log_test("Web Server Response", False, f"الحالة: {response.status_code}")
            
            # اختبار معلومات النظام
            response = requests.get(f"{self.base_url}/api/system/info", timeout=10)
            
            if response.status_code == 200:
                info = response.json()
                self.log_test("System Info API", True, 
                            f"النسخة: {info.get('version', 'غير محدد')}")
            else:
                self.log_test("System Info API", False, f"الحالة: {response.status_code}")
                
        except requests.ConnectionError:
            self.log_test("Web Server", False, "لا يمكن الاتصال بالخادم")
        except Exception as e:
            self.log_test("Web Server", False, str(e))
    
    def test_api_endpoints(self):
        """اختبار نقاط API"""
        print("\n🔗 اختبار نقاط API...")
        
        # أولاً، محاولة تسجيل الدخول للحصول على رمز المصادقة
        try:
            login_data = {
                "username": "admin",
                "password": "admin123"
            }
            
            response = requests.post(f"{self.base_url}/api/auth/login", json=login_data, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    self.auth_token = result.get("token")
                    self.log_test("API Login", True, "تسجيل دخول ناجح")
                else:
                    self.log_test("API Login", False, result.get("error", "فشل تسجيل الدخول"))
            else:
                self.log_test("API Login", False, f"الحالة: {response.status_code}")
                
        except Exception as e:
            self.log_test("API Login", False, str(e))
        
        # اختبار نقاط API المختلفة (إذا توفر رمز المصادقة)
        if self.auth_token:
            headers = {"Authorization": f"Bearer {self.auth_token}"}
            
            api_endpoints = [
                ("/api/database/overview", "Database Overview"),
                ("/api/reports/predefined", "Predefined Reports")
            ]
            
            for endpoint, name in api_endpoints:
                try:
                    response = requests.get(f"{self.base_url}{endpoint}", headers=headers, timeout=10)
                    
                    if response.status_code == 200:
                        self.log_test(f"API {name}", True, "استجابة صحيحة")
                    else:
                        self.log_test(f"API {name}", False, f"الحالة: {response.status_code}")
                        
                except Exception as e:
                    self.log_test(f"API {name}", False, str(e))
    
    def test_performance(self):
        """اختبار الأداء"""
        print("\n⚡ اختبار الأداء...")
        
        try:
            # اختبار سرعة الاستجابة
            start_time = time.time()
            response = requests.get(f"{self.base_url}/api/system/info", timeout=10)
            response_time = time.time() - start_time
            
            if response_time < 2.0:  # أقل من ثانيتين
                self.log_test("Response Time", True, f"{response_time:.3f} ثانية")
            else:
                self.log_test("Response Time", False, f"{response_time:.3f} ثانية (بطيء)")
                
        except Exception as e:
            self.log_test("Performance Test", False, str(e))
    
    def run_all_tests(self):
        """تشغيل جميع الاختبارات"""
        self.print_header()
        
        print(f"🕐 بدء الاختبارات: {self.test_results['start_time'].strftime('%Y-%m-%d %H:%M:%S')}")
        print("-" * 70)
        
        # تشغيل الاختبارات
        self.test_system_requirements()
        self.test_database_connection()
        self.test_security_system()
        self.test_ai_assistant()
        self.test_web_server()
        self.test_api_endpoints()
        self.test_performance()
        
        # طباعة الملخص
        self.print_summary()
    
    def print_summary(self):
        """طباعة ملخص النتائج"""
        end_time = datetime.now()
        duration = end_time - self.test_results['start_time']
        
        print("\n" + "=" * 70)
        print("📊 ملخص نتائج الاختبار")
        print("=" * 70)
        
        total_tests = self.test_results['passed'] + self.test_results['failed']
        success_rate = (self.test_results['passed'] / total_tests * 100) if total_tests > 0 else 0
        
        print(f"📈 إجمالي الاختبارات: {total_tests}")
        print(f"✅ نجح: {self.test_results['passed']}")
        print(f"❌ فشل: {self.test_results['failed']}")
        print(f"📊 معدل النجاح: {success_rate:.1f}%")
        print(f"⏱️ مدة الاختبار: {duration.total_seconds():.2f} ثانية")
        
        if self.test_results['failed'] > 0:
            print("\n🚨 الاختبارات الفاشلة:")
            for error in self.test_results['errors']:
                print(f"   • {error['test']}: {error['message']}")
        
        # تقييم عام
        if success_rate >= 90:
            print(f"\n🎉 النظام في حالة ممتازة! ({success_rate:.1f}%)")
        elif success_rate >= 70:
            print(f"\n👍 النظام في حالة جيدة مع بعض التحسينات المطلوبة ({success_rate:.1f}%)")
        else:
            print(f"\n⚠️ النظام يحتاج مراجعة وإصلاحات ({success_rate:.1f}%)")
        
        print("=" * 70)
    
    def save_results(self, filename=None):
        """حفظ نتائج الاختبار"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"test_results_{timestamp}.json"
        
        filepath = project_root / "logs" / filename
        filepath.parent.mkdir(exist_ok=True)
        
        # إضافة معلومات إضافية
        self.test_results['end_time'] = datetime.now().isoformat()
        self.test_results['duration_seconds'] = (
            datetime.now() - self.test_results['start_time']
        ).total_seconds()
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.test_results, f, ensure_ascii=False, indent=2)
        
        print(f"💾 تم حفظ نتائج الاختبار في: {filepath}")

def main():
    """الدالة الرئيسية"""
    import argparse
    
    parser = argparse.ArgumentParser(description='اختبار شامل لمساعد دلمون الذكي')
    parser.add_argument('--url', default='http://localhost:5000', 
                       help='رابط الخادم (افتراضي: http://localhost:5000)')
    parser.add_argument('--save', action='store_true', 
                       help='حفظ نتائج الاختبار')
    
    args = parser.parse_args()
    
    # إنشاء وتشغيل الاختبارات
    test_suite = DelmonAITestSuite(args.url)
    test_suite.run_all_tests()
    
    if args.save:
        test_suite.save_results()

if __name__ == '__main__':
    main()