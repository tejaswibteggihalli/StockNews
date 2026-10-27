import socket
from urllib.parse import urlparse
from osintx.modules.base import BaseModule

def normalize_domain(value):
    value = value.strip()
    if "://" in value: value = urlparse(value).hostname or ""
    else: value = value.split("/")[0].split(":")[0]
    return value.strip(".").lower()

class DomainModule(BaseModule):
    name = "Domain DNS resolution"
    def run(self, target):
        domain = normalize_domain(target)
        if not domain or " " in domain or "." not in domain:
            return self.result("error", "Enter a domain such as example.com.")
        try:
            ips = sorted({x[4][0] for x in socket.getaddrinfo(domain, None, type=socket.SOCK_STREAM)})
        except socket.gaierror as e:
            return self.result("warning", "DNS resolution failed.", {"domain":domain,"error":str(e)})
        reverse = {}
        for ip in ips:
            try: reverse[ip] = socket.gethostbyaddr(ip)[0]
            except (socket.herror, socket.gaierror, OSError): reverse[ip] = None
        return self.result("ok", f"Resolved {domain} to {len(ips)} address(es).",
                           {"domain":domain,"addresses":ips,"reverse_dns":reverse})
