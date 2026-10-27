import ipaddress, socket
from osintx.modules.base import BaseModule
class IPAddressModule(BaseModule):
    name = "IP parsing and reverse DNS"
    def run(self, target):
        try: ip = ipaddress.ip_address(target.strip())
        except ValueError: return self.result("error", "Enter a valid IPv4 or IPv6 address.")
        try:
            host, aliases, addresses = socket.gethostbyaddr(str(ip))
            reverse = {"hostname":host,"aliases":aliases,"addresses":addresses}
        except (socket.herror, socket.gaierror, OSError):
            reverse = {"hostname":None,"note":"No reverse-DNS record returned."}
        return self.result("ok", "IP parsed; reverse DNS checked.",
            {"ip":str(ip),"version":ip.version,"is_global":ip.is_global,"is_private":ip.is_private,
             "is_loopback":ip.is_loopback,"is_reserved":ip.is_reserved,"reverse_dns":reverse})
