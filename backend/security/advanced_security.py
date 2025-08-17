"""
🔐 وحدة الأمان المتقدمة - مساعد دلمون الذكي
نظام حماية متعدد المستويات للبيانات الحساسة والمالية
"""

import hashlib
import hmac
import secrets
import jwt
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum
import logging
from functools import wraps
import ipaddress

# إعداد نظام التسجيل الأمني
security_logger = logging.getLogger('security')
security_logger.setLevel(logging.INFO)

class SecurityLevel(Enum):
    """مستويات الأمان"""
    CRITICAL = "CRITICAL"    # بيانات سرية للغاية
    HIGH = "HIGH"           # بيانات حساسة
    MEDIUM = "MEDIUM"       # بيانات مهمة
    LOW = "LOW"            # بيانات عامة

class UserRole(Enum):
    """أدوار المستخدمين"""
    SUPER_ADMIN = "SUPER_ADMIN"     # مدير عام
    CEO = "CEO"                     # المدير التنفيذي
    CFO = "CFO"                     # المدير المالي
    MANAGER = "MANAGER"             # مدير قسم
    ANALYST = "ANALYST"             # محلل
    VIEWER = "VIEWER"               # مشاهد فقط
    GUEST = "GUEST"                 # ضيف

class OperationType(Enum):
    """أنواع العمليات"""
    READ = "READ"
    CREATE = "CREATE"
    UPDATE = "UPDATE" 
    DELETE = "DELETE"
    EXPORT = "EXPORT"
    ANALYZE = "ANALYZE"

@dataclass
class SecurityPolicy:
    """سياسة الأمان"""
    name: str
    description: str
    allowed_roles: List[UserRole]
    allowed_operations: List[OperationType]
    security_level: SecurityLevel
    additional_checks: List[str] = None

@dataclass
class SecurityEvent:
    """حدث أمني"""
    timestamp: datetime
    user_id: str
    user_role: UserRole
    operation: OperationType
    resource: str
    ip_address: str
    success: bool
    risk_score: int
    details: Dict[str, Any] = None

class SecurityManager:
    """
    🛡️ مدير الأمان المتقدم
    يوفر حماية شاملة للنظام والبيانات
    """
    
    def __init__(self, secret_key: str = None):
        self.secret_key = secret_key or secrets.token_urlsafe(32)
        self.security_policies = {}
        self.security_events = []
        self.blocked_ips = set()
        self.failed_attempts = {}
        
        # تحميل السياسات الافتراضية
        self._load_default_policies()
        
        security_logger.info("🛡️ تم تهيئة مدير الأمان بنجاح")
    
    def _load_default_policies(self):
        """تحميل السياسات الأمنية الافتراضية"""
        
        # سياسة البيانات المالية الحساسة
        self.security_policies["financial_data"] = SecurityPolicy(
            name="البيانات المالية",
            description="حماية البيانات المالية والمحاسبية",
            allowed_roles=[UserRole.CEO, UserRole.CFO, UserRole.SUPER_ADMIN],
            allowed_operations=[OperationType.READ, OperationType.ANALYZE],
            security_level=SecurityLevel.HIGH,
            additional_checks=["two_factor_auth", "ip_whitelist"]
        )
        
        # سياسة الرواتب والمعلومات الشخصية
        self.security_policies["salary_data"] = SecurityPolicy(
            name="بيانات الرواتب",
            description="حماية رواتب الموظفين والمعلومات الشخصية",
            allowed_roles=[UserRole.CEO, UserRole.SUPER_ADMIN],
            allowed_operations=[OperationType.READ],
            security_level=SecurityLevel.CRITICAL,
            additional_checks=["executive_approval", "audit_log"]
        )
        
        # سياسة التقارير العامة
        self.security_policies["general_reports"] = SecurityPolicy(
            name="التقارير العامة",
            description="تقارير الأداء والإحصائيات العامة",
            allowed_roles=[UserRole.MANAGER, UserRole.ANALYST, UserRole.CEO, UserRole.CFO],
            allowed_operations=[OperationType.READ, OperationType.ANALYZE, OperationType.EXPORT],
            security_level=SecurityLevel.MEDIUM
        )
        
        # سياسة بيانات العملاء
        self.security_policies["customer_data"] = SecurityPolicy(
            name="بيانات العملاء",
            description="معلومات العملاء والمبيعات",
            allowed_roles=[UserRole.MANAGER, UserRole.ANALYST, UserRole.CEO],
            allowed_operations=[OperationType.READ, OperationType.ANALYZE],
            security_level=SecurityLevel.HIGH,
            additional_checks=["data_anonymization"]
        )
    
    def authenticate_user(self, username: str, password: str, ip_address: str) -> Dict[str, Any]:
        """
        🔐 مصادقة المستخدم مع فحوصات أمنية متقدمة
        """
        auth_result = {
            "success": False,
            "user_id": None,
            "role": None,
            "token": None,
            "expires_at": None,
            "warnings": [],
            "security_level": SecurityLevel.LOW
        }
        
        try:
            # فحص IP المحظورة
            if self._is_ip_blocked(ip_address):
                self._log_security_event(
                    user_id=username,
                    operation=OperationType.READ,
                    resource="authentication",
                    ip_address=ip_address,
                    success=False,
                    risk_score=90,
                    details={"reason": "blocked_ip"}
                )
                auth_result["warnings"].append("🚫 عنوان IP محظور")
                return auth_result
            
            # فحص محاولات الدخول الفاشلة
            if self._check_failed_attempts(username, ip_address):
                auth_result["warnings"].append("⚠️ تم تجاوز عدد المحاولات المسموح")
                return auth_result
            
            # التحقق من بيانات المستخدم (يجب ربطها بقاعدة البيانات)
            user_data = self._validate_credentials(username, password)
            
            if user_data:
                # إنشاء token آمن
                token_data = {
                    "user_id": user_data["user_id"],
                    "username": username,
                    "role": user_data["role"],
                    "exp": datetime.utcnow() + timedelta(hours=8),
                    "iat": datetime.utcnow(),
                    "security_level": user_data.get("security_level", SecurityLevel.MEDIUM.value)
                }
                
                token = jwt.encode(token_data, self.secret_key, algorithm='HS256')
                
                auth_result.update({
                    "success": True,
                    "user_id": user_data["user_id"],
                    "role": user_data["role"],
                    "token": token,
                    "expires_at": token_data["exp"].isoformat(),
                    "security_level": SecurityLevel(user_data.get("security_level", SecurityLevel.MEDIUM.value))
                })
                
                # تسجيل الدخول الناجح
                self._log_security_event(
                    user_id=user_data["user_id"],
                    user_role=UserRole(user_data["role"]),
                    operation=OperationType.READ,
                    resource="authentication",
                    ip_address=ip_address,
                    success=True,
                    risk_score=10
                )
                
                # إعادة تعيين محاولات الفشل
                self._reset_failed_attempts(username, ip_address)
                
            else:
                # تسجيل المحاولة الفاشلة
                self._record_failed_attempt(username, ip_address)
                auth_result["warnings"].append("❌ بيانات الدخول غير صحيحة")
                
        except Exception as e:
            security_logger.error(f"خطأ في المصادقة: {str(e)}")
            auth_result["warnings"].append("🔧 خطأ في النظام")
        
        return auth_result
    
    def authorize_operation(self, token: str, operation: OperationType, 
                          resource: str, additional_data: Dict = None) -> Dict[str, Any]:
        """
        🔑 تخويل العمليات بناءً على الدور والصلاحيات
        """
        auth_result = {
            "authorized": False,
            "user_data": None,
            "warnings": [],
            "required_actions": []
        }
        
        try:
            # فك تشفير الرمز المميز
            payload = jwt.decode(token, self.secret_key, algorithms=['HS256'])
            user_role = UserRole(payload["role"])
            user_id = payload["user_id"]
            
            # تحديد السياسة المناسبة للمورد
            applicable_policy = self._get_applicable_policy(resource)
            
            if not applicable_policy:
                auth_result["warnings"].append("⚠️ لا توجد سياسة أمان محددة لهذا المورد")
                return auth_result
            
            # فحص الدور المخول
            if user_role not in applicable_policy.allowed_roles:
                auth_result["warnings"].append(f"🚫 الدور {user_role.value} غير مخول لهذا المورد")
                
                # تسجيل محاولة وصول غير مخولة
                self._log_security_event(
                    user_id=user_id,
                    user_role=user_role,
                    operation=operation,
                    resource=resource,
                    ip_address=additional_data.get("ip_address", "unknown") if additional_data else "unknown",
                    success=False,
                    risk_score=70,
                    details={"reason": "unauthorized_role"}
                )
                return auth_result
            
            # فحص نوع العملية
            if operation not in applicable_policy.allowed_operations:
                auth_result["warnings"].append(f"🚫 العملية {operation.value} غير مسموحة لهذا المورد")
                return auth_result
            
            # فحوصات إضافية حسب السياسة
            if applicable_policy.additional_checks:
                additional_check_result = self._perform_additional_checks(
                    applicable_policy.additional_checks,
                    user_id,
                    user_role,
                    additional_data or {}
                )
                
                if not additional_check_result["passed"]:
                    auth_result["required_actions"] = additional_check_result["required_actions"]
                    auth_result["warnings"].extend(additional_check_result["warnings"])
                    return auth_result
            
            # العملية مخولة
            auth_result.update({
                "authorized": True,
                "user_data": {
                    "user_id": user_id,
                    "role": user_role,
                    "security_level": applicable_policy.security_level
                }
            })
            
            # تسجيل العملية المخولة
            self._log_security_event(
                user_id=user_id,
                user_role=user_role,
                operation=operation,
                resource=resource,
                ip_address=additional_data.get("ip_address", "unknown") if additional_data else "unknown",
                success=True,
                risk_score=5
            )
            
        except jwt.ExpiredSignatureError:
            auth_result["warnings"].append("⏰ انتهت صلاحية الجلسة")
        except jwt.InvalidTokenError:
            auth_result["warnings"].append("🔒 رمز مميز غير صالح")
        except Exception as e:
            security_logger.error(f"خطأ في التخويل: {str(e)}")
            auth_result["warnings"].append("🔧 خطأ في التخويل")
        
        return auth_result
    
    def scan_query_for_threats(self, query: str, user_role: UserRole) -> Dict[str, Any]:
        """
        🔍 فحص الاستعلامات للتهديدات الأمنية المحتملة
        """
        threat_result = {
            "is_safe": True,
            "risk_score": 0,
            "threats_detected": [],
            "recommendations": [],
            "blocked_patterns": []
        }
        
        query_lower = query.lower()
        
        # أنماط خطيرة محظورة تماماً
        critical_patterns = [
            r"drop\s+table",
            r"delete\s+from.*where\s+1\s*=\s*1",
            r"truncate\s+table",
            r"alter\s+table",
            r"create\s+user",
            r"grant\s+",
            r"exec\s*\(",
            r"xp_cmdshell",
            r"sp_executesql"
        ]
        
        # أنماط مشبوهة تحتاج تحذير
        suspicious_patterns = [
            r"union\s+select",
            r"or\s+1\s*=\s*1",
            r"and\s+1\s*=\s*1", 
            r"--",
            r"/\*.*\*/",
            r"char\s*\(",
            r"ascii\s*\(",
            r"substring\s*\("
        ]
        
        # فحص الأنماط الخطيرة
        for pattern in critical_patterns:
            if re.search(pattern, query_lower):
                threat_result["is_safe"] = False
                threat_result["risk_score"] += 90
                threat_result["threats_detected"].append(f"نمط خطير: {pattern}")
                threat_result["blocked_patterns"].append(pattern)
        
        # فحص الأنماط المشبوهة
        for pattern in suspicious_patterns:
            if re.search(pattern, query_lower):
                threat_result["risk_score"] += 30
                threat_result["threats_detected"].append(f"نمط مشبوه: {pattern}")
                
                # إذا كان المستخدم ليس مدير، احجب الاستعلام
                if user_role not in [UserRole.SUPER_ADMIN, UserRole.CEO]:
                    threat_result["is_safe"] = False
        
        # فحص كلمات مفاتيح البيانات الحساسة
        sensitive_keywords = ["password", "pwd", "secret", "salary", "ssn", "credit_card"]
        for keyword in sensitive_keywords:
            if keyword in query_lower:
                threat_result["risk_score"] += 40
                threat_result["threats_detected"].append(f"بيانات حساسة: {keyword}")
                
                # التحقق من صلاحية الوصول للبيانات الحساسة
                if user_role not in [UserRole.CEO, UserRole.CFO, UserRole.SUPER_ADMIN]:
                    threat_result["is_safe"] = False
        
        # توصيات أمنية
        if threat_result["risk_score"] > 50:
            threat_result["recommendations"].append("🔒 يُنصح بمراجعة هذا الاستعلام من قبل مدير النظام")
        
        if threat_result["risk_score"] > 80:
            threat_result["recommendations"].append("🚨 استعلام عالي المخاطر - يحتاج موافقة إضافية")
        
        return threat_result
    
    def _validate_credentials(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        """التحقق من بيانات المستخدم (محمولة من قاعدة البيانات)"""
        # في التطبيق الحقيقي، يجب الاستعلام من قاعدة البيانات
        # هذا مثال للتوضيح
        test_users = {
            "admin": {
                "user_id": "admin_001",
                "password_hash": self._hash_password("admin123"),
                "role": UserRole.SUPER_ADMIN.value,
                "security_level": SecurityLevel.CRITICAL.value
            },
            "ceo": {
                "user_id": "ceo_001", 
                "password_hash": self._hash_password("ceo123"),
                "role": UserRole.CEO.value,
                "security_level": SecurityLevel.HIGH.value
            },
            "analyst": {
                "user_id": "analyst_001",
                "password_hash": self._hash_password("analyst123"),
                "role": UserRole.ANALYST.value,
                "security_level": SecurityLevel.MEDIUM.value
            }
        }
        
        user_data = test_users.get(username)
        if user_data and self._verify_password(password, user_data["password_hash"]):
            return user_data
        
        return None
    
    def _hash_password(self, password: str) -> str:
        """تشفير كلمة المرور"""
        salt = secrets.token_hex(16)
        password_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
        return f"{salt}:{password_hash.hex()}"
    
    def _verify_password(self, password: str, stored_hash: str) -> bool:
        """التحقق من كلمة المرور"""
        try:
            salt, hash_hex = stored_hash.split(':')
            password_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
            return hmac.compare_digest(password_hash.hex(), hash_hex)
        except:
            return False
    
    def _is_ip_blocked(self, ip_address: str) -> bool:
        """فحص ما إذا كان عنوان IP محظور"""
        return ip_address in self.blocked_ips
    
    def _check_failed_attempts(self, username: str, ip_address: str) -> bool:
        """فحص محاولات الدخول الفاشلة"""
        key = f"{username}:{ip_address}"
        attempts = self.failed_attempts.get(key, {"count": 0, "timestamp": datetime.now()})
        
        # إذا كانت أكثر من 5 محاولات في آخر 15 دقيقة
        if attempts["count"] >= 5:
            time_diff = datetime.now() - attempts["timestamp"]
            if time_diff < timedelta(minutes=15):
                return True
        
        return False
    
    def _record_failed_attempt(self, username: str, ip_address: str):
        """تسجيل محاولة دخول فاشلة"""
        key = f"{username}:{ip_address}"
        if key in self.failed_attempts:
            self.failed_attempts[key]["count"] += 1
        else:
            self.failed_attempts[key] = {"count": 1, "timestamp": datetime.now()}
        
        # حظر IP بعد 10 محاولات فاشلة
        if self.failed_attempts[key]["count"] >= 10:
            self.blocked_ips.add(ip_address)
            security_logger.warning(f"🚫 تم حظر IP: {ip_address}")
    
    def _reset_failed_attempts(self, username: str, ip_address: str):
        """إعادة تعيين محاولات الفشل"""
        key = f"{username}:{ip_address}"
        if key in self.failed_attempts:
            del self.failed_attempts[key]
    
    def _get_applicable_policy(self, resource: str) -> Optional[SecurityPolicy]:
        """تحديد السياسة المناسبة للمورد"""
        # منطق تحديد السياسة بناءً على نوع المورد
        if "salary" in resource.lower() or "payroll" in resource.lower():
            return self.security_policies.get("salary_data")
        elif "financial" in resource.lower() or "revenue" in resource.lower():
            return self.security_policies.get("financial_data")
        elif "customer" in resource.lower():
            return self.security_policies.get("customer_data")
        else:
            return self.security_policies.get("general_reports")
    
    def _perform_additional_checks(self, checks: List[str], user_id: str, 
                                 user_role: UserRole, additional_data: Dict) -> Dict[str, Any]:
        """تنفيذ فحوصات إضافية"""
        result = {
            "passed": True,
            "warnings": [],
            "required_actions": []
        }
        
        for check in checks:
            if check == "two_factor_auth":
                # فحص المصادقة الثنائية (مثال)
                if not additional_data.get("two_factor_token"):
                    result["passed"] = False
                    result["required_actions"].append("two_factor_auth")
                    result["warnings"].append("🔐 مطلوب مصادقة ثنائية")
            
            elif check == "ip_whitelist":
                # فحص القائمة البيضاء لعناوين IP
                ip_address = additional_data.get("ip_address")
                if ip_address and not self._is_ip_whitelisted(ip_address):
                    result["passed"] = False
                    result["warnings"].append("🌐 عنوان IP غير مدرج في القائمة البيضاء")
            
            elif check == "executive_approval":
                # مطلوب موافقة تنفيذية
                if not additional_data.get("executive_approval"):
                    result["passed"] = False
                    result["required_actions"].append("executive_approval")
                    result["warnings"].append("👔 مطلوب موافقة تنفيذية")
        
        return result
    
    def _is_ip_whitelisted(self, ip_address: str) -> bool:
        """فحص ما إذا كان IP في القائمة البيضاء"""
        # قائمة بيضاء مؤقتة للمثال
        whitelist = ["127.0.0.1", "192.168.1.0/24", "10.0.0.0/8"]
        
        try:
            ip = ipaddress.ip_address(ip_address)
            for allowed in whitelist:
                if "/" in allowed:
                    if ip in ipaddress.ip_network(allowed):
                        return True
                else:
                    if ip == ipaddress.ip_address(allowed):
                        return True
        except:
            pass
        
        return False
    
    def _log_security_event(self, user_id: str, operation: OperationType, 
                          resource: str, ip_address: str, success: bool, 
                          risk_score: int, user_role: UserRole = None, 
                          details: Dict[str, Any] = None):
        """تسجيل الأحداث الأمنية"""
        event = SecurityEvent(
            timestamp=datetime.now(),
            user_id=user_id,
            user_role=user_role or UserRole.GUEST,
            operation=operation,
            resource=resource,
            ip_address=ip_address,
            success=success,
            risk_score=risk_score,
            details=details
        )
        
        self.security_events.append(event)
        
        # تسجيل في السجلات
        log_level = logging.WARNING if not success or risk_score > 50 else logging.INFO
        security_logger.log(
            log_level,
            f"Security Event: {user_id} {operation.value} {resource} "
            f"from {ip_address} - {'SUCCESS' if success else 'FAILED'} (Risk: {risk_score})"
        )
    
    def get_security_report(self, days: int = 7) -> Dict[str, Any]:
        """إنشاء تقرير أمني"""
        cutoff_date = datetime.now() - timedelta(days=days)
        recent_events = [e for e in self.security_events if e.timestamp >= cutoff_date]
        
        report = {
            "period_days": days,
            "total_events": len(recent_events),
            "successful_events": len([e for e in recent_events if e.success]),
            "failed_events": len([e for e in recent_events if not e.success]),
            "high_risk_events": len([e for e in recent_events if e.risk_score > 70]),
            "blocked_ips": len(self.blocked_ips),
            "most_active_users": {},
            "most_common_operations": {},
            "security_recommendations": []
        }
        
        # تحليل المستخدمين الأكثر نشاطاً
        user_activity = {}
        for event in recent_events:
            user_activity[event.user_id] = user_activity.get(event.user_id, 0) + 1
        
        report["most_active_users"] = dict(sorted(user_activity.items(), 
                                                key=lambda x: x[1], reverse=True)[:10])
        
        # تحليل العمليات الشائعة
        operation_counts = {}
        for event in recent_events:
            op = event.operation.value
            operation_counts[op] = operation_counts.get(op, 0) + 1
        
        report["most_common_operations"] = dict(sorted(operation_counts.items(),
                                                     key=lambda x: x[1], reverse=True))
        
        # توصيات أمنية
        if report["failed_events"] > report["successful_events"] * 0.1:
            report["security_recommendations"].append("⚠️ نسبة عالية من العمليات الفاشلة - مراجعة الأمان")
        
        if report["high_risk_events"] > 0:
            report["security_recommendations"].append("🚨 توجد أحداث عالية المخاطر - تحقيق فوري مطلوب")
        
        return report

# دالة لإنشاء مدير أمان عام
def create_security_manager() -> SecurityManager:
    """إنشاء مثيل من مدير الأمان"""
    return SecurityManager()

# ديكوريتر للتحقق من الصلاحيات
def require_permission(operation: OperationType, resource: str):
    """ديكوريتر للتحقق من صلاحيات العملية"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # يجب تمرير token في kwargs أو من السياق
            token = kwargs.get('token') or getattr(wrapper, 'token', None)
            
            if not token:
                return {"error": "🔒 رمز المصادقة مطلوب", "authorized": False}
            
            security_manager = create_security_manager()
            auth_result = security_manager.authorize_operation(token, operation, resource)
            
            if not auth_result["authorized"]:
                return {
                    "error": "🚫 غير مخول لهذه العملية",
                    "authorized": False,
                    "warnings": auth_result["warnings"]
                }
            
            # إضافة معلومات المستخدم للدالة
            kwargs['user_data'] = auth_result["user_data"]
            return func(*args, **kwargs)
        
        return wrapper
    return decorator

if __name__ == "__main__":
    # اختبار سريع لنظام الأمان
    print("🛡️ اختبار نظام الأمان...")
    
    security_manager = create_security_manager()
    
    # اختبار المصادقة
    auth_result = security_manager.authenticate_user("admin", "admin123", "127.0.0.1")
    print(f"المصادقة: {'نجحت' if auth_result['success'] else 'فشلت'}")
    
    if auth_result["success"]:
        # اختبار التخويل
        token = auth_result["token"]
        auth_check = security_manager.authorize_operation(
            token, 
            OperationType.READ, 
            "financial_data"
        )
        print(f"التخويل: {'مخول' if auth_check['authorized'] else 'غير مخول'}")
    
    # اختبار فحص الاستعلامات
    threat_scan = security_manager.scan_query_for_threats(
        "SELECT * FROM users WHERE 1=1",
        UserRole.ANALYST
    )
    print(f"فحص التهديدات: {'آمن' if threat_scan['is_safe'] else 'خطير'}")
    
    print("✅ اكتمل اختبار نظام الأمان")