from db import get_user, get_user_id
from calculate_user import compute_user_metrics, update_user_metrics
from calculate_annot import update_user_annotations
from dateutil import parser

#interface by user and file
def get_interface(username):
    u_id = get_user_id(username)
    # update annots and user for last annotation
    update_user_annotations(u_id)
    update_user_metrics(u_id)
    # get last n annots from user
    user_anns = get_user(u_id).get("annotations")
    last_n = get_last_annotations(user_anns, 3)  # testing
    # compute metrics and suggest interface based on last n
    user_data = compute_user_metrics(last_n)
    interface = suggest_interface(user_data, u_id)
    return interface

def suggest_interface(user_data: dict, user_id) -> int:
    acc_lbl = user_data.get('accuracy_label',0)
    acc_int = user_data.get('accuracy_interval',0)
    agree_lbl = user_data.get('agreement_label',0)
    agree_int = user_data.get('agreement_interval',0)
    over_lbl = user_data.get('overreliance_label',0)
    over_int = user_data.get('overreliance_interval',0)
    engagement = user_data.get('engagementScore',0)

    # If overrelying on labels → force Manual (Interface 0)
    if over_lbl > 0.3:
        log = "overlbl, " + str(over_lbl)
        log_suggestion(user_id, 0, log)
        return 0
    # If overrelying only on intervals → drop intervals, keep class suggestions
    if over_int > 0.3:
        log = "overint, " + str(over_int)
        log_suggestion(user_id, 1, log)
        return 1
    # If engagement is too low → force Manual
    if 0 < engagement < 0.5:
        log = "eng" + str(engagement)
        log_suggestion(user_id, 0, log)
        return 0
    # If blindly agreeing with AI labels and still inaccurate → go Manual
    if agree_lbl > acc_lbl:
        log = "lbl, " + str(agree_lbl) + ">" + str(acc_lbl)
        log_suggestion(user_id, 0, log)
        return 0
    # if blindly agreeing only with intervals
    if agree_int > acc_int:
        log = "int, " +  str(agree_int) + ">" + str(acc_int)
        log_suggestion(user_id, 1, log)
        return 1
    # Doing moderately well → AI classes only
    log = "good, 2"
    log_suggestion(user_id, 2, log)
    return 2


def get_last_annotations(annotations, n):
    # Sort annotations by timestamp descending (newest first)
    cutoff = parser.isoparse("2025-07-03T18:54:56.150Z") #annots from previous testing
    sorted_annots = sorted(
        [a for a in annotations if parser.isoparse(a['createdAt']) > cutoff],
        key=lambda x: parser.isoparse(x['createdAt']),
        reverse=True
    )
    return sorted_annots[:n]

def log_suggestion(username, interface, log):
    filename = "suggestion_log.txt"
    with open(filename, 'a') as file:
        file.write(f"{username},{interface},{log}\n")
