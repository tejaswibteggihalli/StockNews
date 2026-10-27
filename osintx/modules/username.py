from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from osintx.modules.base import BaseModule

class UsernameModule(BaseModule):
    name = "Public username URL checks"
    SITES = {"GitHub":"https://github.com/{u}", "GitLab":"https://gitlab.com/{u}",
             "Reddit":"https://www.reddit.com/user/{u}/"}
    def run(self, target):
        u = target.strip().lstrip("@")
        if not u or len(u)>64 or any(c.isspace() for c in u):
            return self.result("error", "Enter one valid-looking username.")
        found, uncertain = [], []
        for site, template in self.SITES.items():
            url = template.format(u=u)
            try:
                req = Request(url, headers={"User-Agent":"OSINTX/0.1 public profile checker"})
                with urlopen(req, timeout=5) as r:
                    found.append({"site":site,"url":url,"http_status":r.status})
            except HTTPError as e:
                uncertain.append({"site":site,"url":url,"http_status":e.code})
            except (URLError, TimeoutError, OSError) as e:
                uncertain.append({"site":site,"url":url,"error":type(e).__name__})
        return self.result("ok" if found else "warning", f"{len(found)} URLs responded; manually verify.",
                           {"matches":found,"other_checks":uncertain,
                            "caveat":"A response is not proof of account ownership; anti-bot behavior can mislead."})
