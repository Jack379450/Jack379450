import ldap
import os

# 强制使用 SASL 认证
url = "ldap://127.0.0.1"
try:
    print(f"正在尝试通过 SASL 认证连接 {url}...")
    # 告诉 LDAP 库使用系统默认的凭据缓存
    os.environ['KRB5CCNAME'] = '/tmp/krb5cc_0' 
    conn = ldap.initialize(url)
    # 使用 SASL 交互绑定
    conn.sasl_interactive_bind_s("", ldap.sasl.gssapi())
    print("✅ SASL 登录成功！")
except Exception as e:
    print(f"❌ 认证依然失败: {e}")