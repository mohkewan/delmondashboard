#!/usr/bin/env python3
"""
🚀 سكريبت تشغيل مساعد دلمون الذكي
سكريبت شامل لتشغيل وإدارة النظام
"""

import os
import sys
import subprocess
import time
import signal
import argparse
from pathlib import Path

# إضافة مسار المشروع
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def print_banner():
    """طباعة شعار النظام"""
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║               🤖 مساعد دلمون الذكي                        ║
    ║                                                              ║
    ║           نظام التحليل المالي والإداري المتقدم              ║
    ║                                                              ║
    ║  🏢 شركة: دلمون تيم                                         ║
    ║  🔧 النسخة: 2.0.0                                           ║
    ║  🛡️ الأمان: متقدم ومتعدد المستويات                         ║
    ║  🧠 الذكاء الاصطناعي: GPT-4 مع تحليل مالي متخصص           ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def check_requirements():
    """فحص المتطلبات الأساسية"""
    print("🔍 فحص المتطلبات الأساسية...")
    
    # فحص Python
    python_version = sys.version_info
    if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 8):
        print("❌ يتطلب Python 3.8 أو أحدث")
        return False
    
    print(f"✅ Python {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    # فحص الملفات المطلوبة
    required_files = [
        'app.py',
        'requirements.txt',
        'backend/config/database_config.py',
        'backend/services/delmon_ai_assistant.py',
        'backend/security/advanced_security.py'
    ]
    
    for file_path in required_files:
        full_path = project_root / file_path
        if not full_path.exists():
            print(f"❌ ملف مطلوب غير موجود: {file_path}")
            return False
        print(f"✅ {file_path}")
    
    return True

def install_requirements():
    """تثبيت المتطلبات"""
    print("📦 تثبيت المتطلبات...")
    
    requirements_file = project_root / 'requirements.txt'
    
    try:
        result = subprocess.run([
            sys.executable, '-m', 'pip', 'install', '-r', str(requirements_file)
        ], capture_output=True, text=True, cwd=project_root)
        
        if result.returncode == 0:
            print("✅ تم تثبيت المتطلبات بنجاح")
            return True
        else:
            print(f"❌ فشل في تثبيت المتطلبات: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ خطأ في تثبيت المتطلبات: {str(e)}")
        return False

def test_database_connection():
    """اختبار اتصال قاعدة البيانات"""
    print("🔗 اختبار اتصال قاعدة البيانات...")
    
    try:
        from backend.config.database_config import DatabaseConfig
        
        config = DatabaseConfig()
        test_result = config.test_connection()
        
        if test_result['connection_status']:
            print("✅ اتصال قاعدة البيانات ناجح")
            print(f"   📊 قاعدة البيانات: {test_result['database_name']}")
            print(f"   🗄️ عدد الجداول: {test_result['table_count']}")
            return True
        else:
            print(f"❌ فشل اتصال قاعدة البيانات: {test_result['error_message']}")
            return False
            
    except Exception as e:
        print(f"❌ خطأ في اختبار قاعدة البيانات: {str(e)}")
        return False

def create_directories():
    """إنشاء المجلدات المطلوبة"""
    print("📁 إنشاء المجلدات المطلوبة...")
    
    directories = [
        'logs',
        'temp',
        'uploads',
        'exports'
    ]
    
    for directory in directories:
        dir_path = project_root / directory
        dir_path.mkdir(exist_ok=True)
        print(f"✅ {directory}/")

def start_with_pm2():
    """تشغيل باستخدام PM2"""
    print("🚀 تشغيل النظام باستخدام PM2...")
    
    try:
        # التحقق من وجود PM2
        result = subprocess.run(['pm2', '--version'], capture_output=True, text=True)
        if result.returncode != 0:
            print("❌ PM2 غير مثبت، يرجى تثبيته أولاً:")
            print("   npm install -g pm2")
            return False
        
        # تشغيل التطبيق
        ecosystem_config = project_root / 'ecosystem.config.js'
        result = subprocess.run([
            'pm2', 'start', str(ecosystem_config), '--env', 'development'
        ], cwd=project_root)
        
        if result.returncode == 0:
            print("✅ تم تشغيل النظام بنجاح باستخدام PM2")
            
            # عرض حالة PM2
            subprocess.run(['pm2', 'status'])
            
            print("\n📱 الوصول للنظام:")
            print("   🌐 http://localhost:5000")
            print("   📚 API: http://localhost:5000/api/")
            
            print("\n🔧 أوامر إدارة PM2:")
            print("   pm2 status                 - عرض حالة العمليات")
            print("   pm2 logs delmon-ai-assistant - عرض السجلات")
            print("   pm2 restart delmon-ai-assistant - إعادة تشغيل")
            print("   pm2 stop delmon-ai-assistant - إيقاف")
            
            return True
        else:
            print("❌ فشل في تشغيل النظام باستخدام PM2")
            return False
            
    except FileNotFoundError:
        print("❌ PM2 غير موجود، يرجى تثبيته:")
        print("   npm install -g pm2")
        return False
    except Exception as e:
        print(f"❌ خطأ في تشغيل PM2: {str(e)}")
        return False

def start_direct():
    """تشغيل مباشر للتطوير"""
    print("🚀 تشغيل النظام مباشرة...")
    
    try:
        app_path = project_root / 'app.py'
        
        # تعيين متغيرات البيئة
        env = os.environ.copy()
        env['FLASK_APP'] = str(app_path)
        env['FLASK_ENV'] = 'development'
        env['PYTHONPATH'] = str(project_root)
        
        print("🌐 النظام يعمل على: http://localhost:5000")
        print("⏹️  للإيقاف: اضغط Ctrl+C")
        print("-" * 50)
        
        # تشغيل التطبيق
        result = subprocess.run([
            sys.executable, str(app_path)
        ], cwd=project_root, env=env)
        
        return result.returncode == 0
        
    except KeyboardInterrupt:
        print("\n⏹️  تم إيقاف النظام بواسطة المستخدم")
        return True
    except Exception as e:
        print(f"❌ خطأ في التشغيل المباشر: {str(e)}")
        return False

def stop_pm2():
    """إيقاف PM2"""
    print("⏹️  إيقاف النظام...")
    
    try:
        result = subprocess.run(['pm2', 'stop', 'delmon-ai-assistant'])
        if result.returncode == 0:
            print("✅ تم إيقاف النظام بنجاح")
        else:
            print("❌ فشل في إيقاف النظام")
            
    except Exception as e:
        print(f"❌ خطأ في إيقاف النظام: {str(e)}")

def show_status():
    """عرض حالة النظام"""
    print("📊 حالة النظام:")
    
    try:
        result = subprocess.run(['pm2', 'status'], capture_output=True, text=True)
        if result.returncode == 0:
            print(result.stdout)
        else:
            print("❌ لا توجد عمليات PM2 قيد التشغيل")
            
    except Exception as e:
        print(f"❌ خطأ في عرض الحالة: {str(e)}")

def show_logs():
    """عرض السجلات"""
    print("📋 سجلات النظام:")
    
    try:
        subprocess.run(['pm2', 'logs', 'delmon-ai-assistant', '--nostream'])
    except Exception as e:
        print(f"❌ خطأ في عرض السجلات: {str(e)}")

def main():
    """الدالة الرئيسية"""
    parser = argparse.ArgumentParser(description='مساعد دلمون الذكي - سكريبت التشغيل')
    parser.add_argument('action', choices=['start', 'stop', 'restart', 'status', 'logs', 'install'], 
                       help='العملية المطلوبة')
    parser.add_argument('--mode', choices=['pm2', 'direct'], default='pm2',
                       help='طريقة التشغيل')
    
    args = parser.parse_args()
    
    print_banner()
    
    if args.action == 'install':
        print("🔧 تثبيت وإعداد النظام...")
        if not check_requirements():
            sys.exit(1)
        
        if not install_requirements():
            sys.exit(1)
        
        create_directories()
        
        if not test_database_connection():
            print("⚠️  تحذير: فشل اتصال قاعدة البيانات - يرجى مراجعة الإعدادات")
        
        print("\n✅ تم إعداد النظام بنجاح!")
        print("🚀 لتشغيل النظام: python scripts/run_delmon_ai.py start")
        
    elif args.action == 'start':
        if not check_requirements():
            print("❌ يرجى تشغيل: python scripts/run_delmon_ai.py install")
            sys.exit(1)
        
        create_directories()
        
        if args.mode == 'pm2':
            if not start_with_pm2():
                print("⚠️  فشل التشغيل باستخدام PM2، جاري المحاولة بالطريقة المباشرة...")
                start_direct()
        else:
            start_direct()
            
    elif args.action == 'stop':
        stop_pm2()
        
    elif args.action == 'restart':
        print("🔄 إعادة تشغيل النظام...")
        stop_pm2()
        time.sleep(2)
        start_with_pm2()
        
    elif args.action == 'status':
        show_status()
        
    elif args.action == 'logs':
        show_logs()

if __name__ == '__main__':
    main()