import ldap
import sys

# 你的配置
configs = [
    {"url": "ldap://127.0.0.1:389", "name": "标准明文"},
    {"url": "ldaps://127.0.0.1:636", "name": "加密通道"}
]
user_dn = "CN=Administrator,CN=Users,DC=tree,DC=local"
password = "Admin123"

# 强制禁用证书验证
ldap.set_option(ldap.OPT_X_TLS_REQUIRE_CERT, ldap.OPT_X_TLS_NEVER)

for config in configs:
    print(f"\n--- 正在测试: {config['name']} ({config['url']}) ---")
    try:
        conn = ldap.initialize(config['url'])
        conn.set_option(ldap.OPT_REFERRALS, 0)
        conn.set_option(ldap.OPT_NETWORK_TIMEOUT, 5.0)
        conn.simple_bind_s(user_dn, password)
        print(f"✅ 成功！这个配置是通的。")
        conn.unbind_s()
    except ldap.SERVER_DOWN:
        print(f"❌ 失败: 服务未响应 (端口可能没开)。")
    except ldap.INVALID_CREDENTIALS:
        print(f"❌ 失败: 密码错误 (Admin123 不对)。")
    except ldap.LDAPError as e:
        print(f"❌ 失败: 错误详情 -> {e}")

