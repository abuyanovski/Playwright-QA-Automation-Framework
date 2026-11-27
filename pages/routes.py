import re
from urllib.parse import urljoin


def page_url(base_url: str, path: str) -> re.Pattern[str]:
    """Match this exact page, including ParaBank's optional session suffix."""
    url = urljoin(base_url, path)
    return re.compile(rf"^{re.escape(url)}(?:;jsessionid=[^/?#;]+)?(?:[?#].*)?$")
