import math
from db import get_user_annot, get_user, update_annotation
from collections import defaultdict
GROUND_TRUTH_USER = "5a6f4b8f-1e07-4e6f-89dd-f0f695ba2113"


def update_user_annotations(user_id):
    annots = get_user(user_id).get("annotations")
    for a in annots:
        if a.get("engagment") == 0:
            f = calculate_annotation_metrics(a)
            update_annotation(a.get("id"), f)
    print("Updated user ",user_id)



def calculate_annotation_metrics(annotation):
    mouse_length = compute_mouse_path_length(annotation.get('mousePath', []))
    hover_duration = sum(annotation.get('hoverDurations', {}).values())
    ai_hover_count = annotation.get('aiHoverCount', 0)
    click_delays = annotation.get('clickDelays', [])
    avg_click_delay = sum(click_delays) / len(click_delays) if click_delays else 0
    labeling_time = annotation.get('labelingTime', 0)
    interface = annotation.get('interfaceVersion', 2)
    audio = annotation.get('audioFileId')

    user_annotations = annotation.get('annotations', [])
    user_classes = set(anno['annotation'] for anno in user_annotations)
    ai_classes = annotation.get('aiClasses', [])
    ai_annotations = annotation.get('aiAnnotations', [])
    correct_classes = get_classes(GROUND_TRUTH_USER, audio)
    correct_annotations = get_intervals(GROUND_TRUTH_USER, audio)

    label_agreement = get_label_agreement(user_annotations, ai_classes)
    interval_agreement = get_interval_agreement(user_annotations, ai_annotations)
    label_accuracy = get_label_accuracy(user_classes, correct_classes, LABEL_GROUPS)
    interval_accuracy = get_interval_accuracy(user_annotations, correct_annotations, LABEL_GROUPS)
    engagement_score = get_engagement_score(mouse_length, hover_duration, ai_hover_count, avg_click_delay)

    metrics = {
        #'audio': audio,
        #'interface_version': interface,
        #'labeling_time': labeling_time,
        'labelAgreement': label_agreement,
        'intervalAgreement': interval_agreement,
        'labelAccuracy': label_accuracy,
        'intervalAccuracy': interval_accuracy,
        'engagment' : engagement_score,
        'flag': 2 #for second testing
    }
    return metrics



def get_label_accuracy(user_labels, correct_labels, label_groups=None):
    """
       Computes F1 score for user labels vs correct labels, optionally using label groups.
       """
    # Map labels to their group (if defined)
    user_set = map_to_groups(user_labels, label_groups)
    correct_set = map_to_groups(correct_labels, label_groups)

    intersection = user_set & correct_set

    precision = len(intersection) / len(user_set) if user_set else 0
    recall = len(intersection) / len(correct_set) if correct_set else 0

    if precision + recall == 0:
        return 0.0

    f1 = 2 * precision * recall / (precision + recall)
    return f1



def get_interval_accuracy(user_annotations, correct_annotations, label_groups=None, iou_threshold=0.8):
    def group_intervals(annotationss):
        """Group intervals by mapped label."""
        grouped = defaultdict(list)
        for an in annotationss:
            lab = an["annotation"]
            mapped_label = next(iter(map_to_groups([lab], label_groups)))
            grouped[mapped_label].append((an["start"], an["end"]))
        return grouped

    def interval_iou(interval_a, interval_b):
        start1, end1 = interval_a
        start2, end2 = interval_b
        intersection = max(0, min(end1, end2) - max(start1, start2))
        union = max(end1, end2) - min(start1, start2)
        return intersection / union if union > 0 else 0

    # Group intervals by label (or group)
    user_by_label = group_intervals(user_annotations)
    correct_by_label = group_intervals(correct_annotations)

    matched_user = 0
    matched_correct = 0
    total_user = 0
    total_correct = 0

    all_labels = set(user_by_label) | set(correct_by_label)

    for label in all_labels:
        user_intervals = user_by_label.get(label, [])
        correct_intervals = correct_by_label.get(label, [])

        total_user += len(user_intervals)
        total_correct += len(correct_intervals)

        matched_flags = [False] * len(correct_intervals)

        for u_start, u_end in user_intervals:
            for i, (c_start, c_end) in enumerate(correct_intervals):
                if not matched_flags[i] and interval_iou((u_start, u_end), (c_start, c_end)) >= iou_threshold:
                    matched_user += 1
                    matched_flags[i] = True
                    break

        matched_correct += sum(matched_flags)

    precision = matched_user / total_user if total_user else 0
    recall = matched_correct / total_correct if total_correct else 0

    if precision + recall == 0:
        return 0.0

    return 2 * precision * recall / (precision + recall)



def get_classes(user, audio):
    user_annotations = get_user_annot(user, audio).get("annotations",{})
    return set(anno['annotation'] for anno in user_annotations)

def get_intervals(user, audio):
    user_annotations = get_user_annot(user, audio).get("annotations",{})
    return user_annotations



def get_label_agreement(user_annotations, ai_classes):
    user_labels = set(ann['annotation'] for ann in user_annotations)
    ai_label_probs = {cls['label']: cls['prob'] for cls in ai_classes}
    ai_labels = set(ai_label_probs.keys())

    if ai_labels.issubset(user_labels):
        return 1.0

    matched_labels = user_labels.intersection(ai_labels)
    matched_weight = sum(ai_label_probs[l] for l in matched_labels)
    total_weight = sum(ai_label_probs.values())

    return matched_weight / total_weight if total_weight > 0 else 0.0

# getting intervals
def get_interval_agreement(user_annotations, ai_annotations, threshold = 0.8):
    # Group intervals by label
    user_intervals_by_label = defaultdict(list)
    ai_intervals_by_label = defaultdict(list)

    for ann in user_annotations:
        user_intervals_by_label[ann['annotation']].append((ann['start'], ann['end']))
    for ann in ai_annotations:
        ai_intervals_by_label[ann['annotation']].append((ann['start'], ann['end']))

    # All labels from either user or AI
    all_labels = set(user_intervals_by_label.keys()) | set(ai_intervals_by_label.keys())

    ious = []
    for label in all_labels:
        user_merged = merge_intervals(user_intervals_by_label.get(label, []))
        ai_merged = merge_intervals(ai_intervals_by_label.get(label, []))

        if not user_merged and not ai_merged:
            continue  # no intervals at all, skip

        # Compute overlap and union
        overlap = intersection_length(user_merged, ai_merged)
        union = interval_length(user_merged) + interval_length(ai_merged) - overlap

        iou = overlap / union if union > 0 else 0

        if iou >= threshold:
            ious.append(1.0)
        else:
            ious.append(iou)

    if not ious:
        return 0.0

    # Average IoU across all labels
    return sum(ious) / len(ious)



def get_engagement_score(mouse_path, hover_duration, ai_hover, click_delays):
    n1 = normalize(mouse_path, bounds.get("mouse_path_length"))
    n2 = normalize(hover_duration, bounds.get("hover_duration"))
    n3 = normalize(ai_hover, bounds.get("ai_hover_count"))
    n4 = normalize(click_delays, bounds.get("avg_click_delay"))
    return 0.35 * n1 + 0.3 * n2 + 0.1 * n3 + 0.25 * n4

def normalize(value, minmax):
    mini, maxi = minmax
    if maxi == mini:
        return 0.0
    norm = (value - mini) / (maxi - mini)
    return max(0.0, min(1.0, norm))

bounds = { #bounds as p10 and p90
    'mouse_path_length': (1000, 12000),
    'hover_duration': (5000, 55000),
    'ai_hover_count': (0, 8),
    'avg_click_delay': (3, 15)
}

def compute_mouse_path_length(mouse_path):
    if not mouse_path or len(mouse_path) < 2:
        return 0.0
    return sum(
        math.sqrt((mouse_path[i + 1]['x'] - mouse_path[i]['x']) ** 2 +
                  (mouse_path[i + 1]['y'] - mouse_path[i]['y']) ** 2)
        for i in range(len(mouse_path) - 1)
    )



#helper functionss
def map_to_groups(labels, label_groups):
    """Maps labels to their group names, or keeps as-is if no group applies."""
    # label_groups = {'speech_group': {'Speech', 'Chatter'}}
    mapped = set()
    for label in labels:
        found = False
        if label_groups:
            for group_name, group_set in label_groups.items():
                if label in group_set:
                    mapped.add(group_name)
                    found = True
                    break
        if not found:
            mapped.add(label)
    return mapped

def merge_intervals(intervals):
    """ Merge overlapping or adjacent intervals in a list of (start, end) tuples """
    if not intervals:
        return []

    # Sort by start time
    intervals = sorted(intervals, key=lambda x: x[0])
    merged = [intervals[0]]

    for current in intervals[1:]:
        last = merged[-1]
        if current[0] <= last[1]:  # overlapping or adjacent
            merged[-1] = (last[0], max(last[1], current[1]))  # merge
        else:
            merged.append(current)
    return merged

def interval_length(intervals):
    """ Calculate total length covered by list of (start, end) intervals """
    return sum(end - start for start, end in intervals)

def intersection_length(intervals1, intervals2):
    """ Calculate total overlap length between two lists of intervals """
    i, j = 0, 0
    overlap = 0.0

    while i < len(intervals1) and j < len(intervals2):
        start1, end1 = intervals1[i]
        start2, end2 = intervals2[j]

        # Find overlap
        start_overlap = max(start1, start2)
        end_overlap = min(end1, end2)

        if start_overlap < end_overlap:
            overlap += end_overlap - start_overlap

        # Move the pointer with smaller endpoint
        if end1 < end2:
            i += 1
        else:
            j += 1

    return overlap

LABEL_GROUPS = {
    'Speech': {
        'Speech', 'Chatter', 'Conversation', 'Crowd',
        'Female speech, woman speaking', 'Male speech, man speaking',
        'Hubbub, speech noise, speech babble', 'Laughter'
    },
    'Singing': {
        'Singing', 'A capella', 'Male singing'
    },
    'Music': {
        'Music', 'Background music', 'Ambient music',
        'Electronic music', 'Electronic dance music', 'Dance music',
        'Rock music', 'Pop music', 'House music', 'Vocal music',
        'Music of Latin America'
    },
    'Guitar': {
        'Musical instrument', 'Guitar', 'Electric guitar', 'Acoustic guitar',
        'Bass guitar'
    },
    'Musical Instruments': {
        'Drum', 'Drum kit', 'Bass drum', 'Drum and bass'
    },
    'Dog': {
        'Dog', 'Bark', 'Whimper (dog)'
    },
    'Bird': {
        'Bird', 'Caw', 'Crow'
    },
    'Baby': {
        'Baby cry, infant cry', 'child cry', 'Crying, sobbing'
    },
    'Children': {
        'Children playing', 'Children shouting', 'Baby laughter', 'Child speech, kid speaking'
    },
    'Vehicle': {
        'Car', 'Vehicle', 'Car passing by', 'Race car, auto racing',
        'Motor vehicle (road)', 'Motorcycle',
        'Engine', 'Accelerating, revving, vroom', 'car accelerating', 'Honk', 'Vehicle horn, car horn, honking',
        'Traffic noise, roadway noise'
    },
    'Emergency': {
        'Siren', 'Ambulance (siren)', 'Police car (siren)',
        'Emergency vehicle', 'Fire engine, fire truck (siren)'
    },
    'Noise': {
        'Noise', 'Static', 'Environmental noise'
    },

    'Applause': {
        'Applause', 'Clapping', 'Greeting clap'
    },
    'Impact/Hit': {
        'Slam', 'Slap, smack', 'Knock', 'Hammer'
    },
    'Intense Vocalization': {
        'Screaming', 'Yell', 'Shout'
    },

    'Whistle': {
        'Whistle', 'Whistling'
    },
    'Water': {
        'Rain', 'Rain on surface', 'Water', 'Splash, splatter'
    },
    'Mechanical': {
        'Air conditioning', 'Buzz', 'Beep, bleep',
        'low frequency beat'
    },
    'Drill':{
            'Drill', 'Tools', 'Power tool'
    }
}




