import requests
import urllib.parse

requests.packages.urllib3.disable_warnings(requests.packages.urllib3.exceptions.InsecureRequestWarning)


def determine_document_type(url: str) -> str:
    # try to determine with common url first
    if 'vimeo' in url or 'youtu' in url:
        return 'video'
    if 'slideshare' in url:
        return 'slideshare'

    # if link starts with / the document is hosted on rd-agri.fr
    if url.startswith('/'):
        url = 'https://rd-agri.fr' + urllib.parse.quote(url)

    # determine with a header request
    try:
        res = requests.head(url, timeout=(4, 20), verify=False)
    except Exception as error:
        print(error)
        return 'unavailable'
    if 'content-type' not in res.headers:
        return 'unavailable'
    match res.headers['content-type'].split(';')[0]:
        case 'application/pdf':
            return 'pdf'
        case 'application/vnd.openxmlformats-officedocument.wordprocessingml.document':
            return 'docx'
        case 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet':
            return 'xlsx'
        case 'application/vnd.openxmlformats-officedocument.presentationml.presentation':
            return 'pptx'
        case 'application/zip':
            return 'zip'
        case 'text/html':
            return 'website'
        case _:
            return 'other'
