import os
import requests
import base64
from dotenv import load_dotenv

load_dotenv()
DOCLING_URL = os.getenv("DOCLING_URL")

queue = []


def fetch_pdf_and_convert_to_base64(url: str) -> str:
    """
    Fetches a file from a URL, reads it into a buffer, and converts it to a base64 string.

    Args:
        url (str): The URL of the PDF to fetch.

    Returns:
        str: The base64-encoded string of the PDF content.
    """
    response = requests.get(url, verify=False, timeout=(3, 30))
    response.raise_for_status()
    if (response.headers["content-type"] != "application/pdf"):
        raise Exception("not a pdf")
    pdf_content = response.content
    return base64.b64encode(pdf_content).decode("utf-8")


def add_to_queue(id, url, filename, retries=0) -> bool:
    global queue
    try:
        base64_content = fetch_pdf_and_convert_to_base64(url)
    except:
        print("Error getting document", id, "content")
        return False

    payload = {
        "file_sources": [{"filename": filename if filename else "document.pdf", "base64_string": base64_content}],
        "options": {
            "from_formats": ["pdf"],
            "to_formats": ["md"],
            "image_export_mode": "placeholder",
            "ocr_engine": "onnxtr",
            "force_ocr": "true",
        },
    }
    headers = {"accept": "application/json", "Content-Type": "application/json"}

    # create async request
    convert_request = requests.post(
        DOCLING_URL + "/v1alpha/convert/source/async",
        json=payload,
        headers=headers,
        timeout=30,
    )

    task_id = convert_request.json()["task_id"]

    if convert_request.status_code != 200 or not (task_id):
        raise Exception("Unable add PDF to docling's queue: " + convert_request.text)

    queue.append(
        {
            "task_id": task_id,
            "id": id,
            "url": url,
            "filename": filename,
            "retries": retries
        }
    )

    return True


def check_queue_status():
    global queue
    results = []
    new_queue = []
    for elem in queue:
        try:
            status = poll_task(elem["task_id"])
            if status == "success":
                # fetch the resulting document
                result_document = requests.get(DOCLING_URL + "/v1alpha/result/" + elem["task_id"])

                if result_document.status_code == 200:
                    md = result_document.json()["document"]["md_content"]
                    results.append((elem["id"], md))
                else:
                    raise Exception("Unable to get ocr content for document", elem["id"])
            elif status == "failure":
                if elem["retries"] < 3:
                    add_to_queue(elem["id"], elem["url"], elem["filename"], elem["retries"] + 1)
                else:
                    print("Error for ocr on document :", elem["id"])
            else:
                new_queue.append(elem)
        except:
            if elem["retries"] < 3:
                add_to_queue(elem[1], elem[2], elem[3])
            else:
                print("Error for ocr on document :", elem["id"])

    queue = new_queue
    return results


def poll_task(task_id):
    poll = requests.get(DOCLING_URL + "/v1alpha/status/poll/" + task_id + "?wait=5")

    json_content = poll.json()

    if poll.status_code != 200 or "task_status" not in json_content:
        raise Exception("Unable to poll docling's queue: " + poll.text)

    return json_content["task_status"]


def queue_length():
    global queue
    return len(queue)


def get_queue_ids():
    return list(map(lambda doc: doc["id"], queue))
