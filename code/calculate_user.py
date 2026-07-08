from statistics import mean
from db import get_good_user_annotations, update_user


def update_user_metrics(user_id):
    data = get_good_user_annotations(user_id, 2) #TESTING ONLY
    updated = compute_user_metrics(data)
    update_user(user_id, updated)



def compute_user_metrics(annots):
    label_accuracies = []
    interval_accuracies = []
    label_agreements = []
    interval_agreements = []
    label_times = []
    engagement_scores = []

    overreliant_label_count = 0
    overreliant_label_total = 0

    overreliant_interval_count = 0
    overreliant_interval_total = 0

    for ann in annots:
        interface = ann['interfaceVersion']  # 0, 1, or 2
        label_acc = ann['labelAccuracy']
        interval_acc = ann['intervalAccuracy']
        label_ag = ann['labelAgreement']
        interval_ag = ann['intervalAgreement']
        time = ann['labelingTime']
        engagement = ann['engagment']

        # Always collect these
        label_accuracies.append(label_acc)
        interval_accuracies.append(interval_acc)
        label_times.append(time)
        engagement_scores.append(engagement)

        # label suggestions (interfaces 1 and 2)
        if interface in (1, 2):
            label_agreements.append(label_ag)
            overreliant_label_total += 1
            if label_ag >= 0.7 > label_acc:
                overreliant_label_count += 1
            if interface == 2: #overreliance for intervals (only in 2)
                interval_agreements.append(interval_ag)
                overreliant_interval_total += 1
                if interval_ag >= 0.7 > interval_acc:
                    overreliant_interval_count += 1

    def safe_mean(lst):
        return mean(lst) if lst else 0.0

    def safe_div(num, denom):
        return num / denom if denom else 0.0

    return {
        'accuracy_label': safe_mean(label_accuracies),
        'accuracy_interval': safe_mean(interval_accuracies),
        'agreement_label': safe_mean(label_agreements),
        'agreement_interval': safe_mean(interval_agreements),
        'overreliance_label': safe_div(overreliant_label_count, overreliant_label_total),
        'overreliance_interval': safe_div(overreliant_interval_count, overreliant_interval_total),
        'labelTimeAvg': safe_mean(label_times),
        'engagementScore': safe_mean(engagement_scores)
    }




