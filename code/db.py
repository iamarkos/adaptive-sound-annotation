import requests

API_BASE = "https://api.soundclassification.famnit.upr.si"

#USER
def get_user_id(username: str) -> str | None:
    response = requests.get(f"{API_BASE}/users")
    if response.status_code != 200:
        print(f"Failed to fetch users: {response.status_code}")
        return None
    users = response.json()
    for user in users:
        if user.get("username") == username:
            return user.get("id")
    print(f"User '{username}' not found.")
    return None

def get_user(user_id: str) -> dict | None:
    url = f"{API_BASE}/users/{user_id}"
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Failed to fetch user {user_id}: Status code {response.status_code}")
        return None


#ANNOTATIONS
def get_annotations() -> dict | None:
    url = f"{API_BASE}/annotation/all"
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Failed to fetch annotations. Status code {response.status_code}")
        return None

def get_annotation(ann_id: str) -> dict | None:
    url = f"{API_BASE}/annotation/{ann_id}"
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Failed to fetch annotation {ann_id}: Status code {response.status_code}")
        return None


#AUDIOS
def get_audios():
    url = f"{API_BASE}/audio"
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Failed to fetch audio {id}: Status code {response.status_code}")
        return None

def get_audio(audio_id: str) -> dict | None:
    url = f"{API_BASE}/audio/{audio_id}"
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Failed to fetch audio {audio_id}: Status code {response.status_code}")
        return None



def get_user_annot(user, file_id):
    annotations = get_user(user).get("annotations")
    for ann in annotations:
        if ann.get("audioFileId") == file_id:
            return ann
    print(f"No annotation found for user {user} and file {file_id}")
    return None


#UPDATE
def update_annotation(annotation_id: str, payload):
    url = f"{API_BASE}/annotation/{annotation_id}"
    response = requests.put(url, json=payload)
    if response.status_code == 200:
        print(f"Updated annotation {annotation_id}")
    else:
        print(f"Failed to update annotation {annotation_id}: {response.status_code}")

def update_user(user_id: str, payload):
    url = f"{API_BASE}/users/{user_id}"
    response = requests.put(url, json=payload)
    if response.status_code == 200:
        print(f"Updated user {user_id}")
    else:
        print(f"Failed to update user {user_id}: {response.status_code}")



#   TESTING ONLY

def get_good_user_annotations(user_id, flag):
    user_annotations = get_user(user_id).get("annotations")
    output = []
    for a in user_annotations:
        if a.get("flag") == flag:
            output.append(a)
    return output



