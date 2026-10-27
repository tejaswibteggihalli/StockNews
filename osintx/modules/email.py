import re, socket
from osintx.modules.base import BaseModule
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
class EmailModule(BaseModule):
    name = "Email syntax and domain DNS"
    def run(self, target):
        email = target.strip()
        if not EMAIL_RE.match(email):
            return self.result("error", "Email syntax does not look valid.", {"input":email})
        domain = email.rsplit("@",1)[1].lower().rstrip(".")
        try:
            ips = sorted({x[4][0] for x in socket.getaddrinfo(domain, None, type=socket.SOCK_STREAM)})
        except socket.gaierror as e:
            return self.result("warning", "Domain DNS lookup failed.", {"domain":domain,"error":str(e)})
        return self.result("ok", "Syntax plausible and domain resolved; mailbox was not tested.",
                           {"domain":domain,"resolved_addresses":ips,
                            "note":"No SMTP probing or account-registration checks."})
