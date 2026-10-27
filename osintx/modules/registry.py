from osintx.modules.username import UsernameModule
from osintx.modules.email import EmailModule
from osintx.modules.domain import DomainModule
from osintx.modules.ip_address import IPAddressModule
MODULES = {"Username":[UsernameModule], "Email":[EmailModule], "Domain":[DomainModule], "IP address":[IPAddressModule]}
def get_modules(target_type):
    return [cls() for cls in MODULES.get(target_type, [])]
