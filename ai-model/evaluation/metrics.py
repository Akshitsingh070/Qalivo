"""
Handwriting Generation Evaluation Metrics
Calculates Character Error Rate (CER) and Word Error Rate (WER) using Levenshtein distance.
"""


def compute_character_error_rate(predicted: str, ground_truth: str) -> float:
    """Computes normalized Character Error Rate (CER). 0.0 is perfect."""
    if not ground_truth:
        return 0.0

    n, m = len(ground_truth), len(predicted)
    dp = list(range(m + 1))
    for i in range(1, n + 1):
        curr = [i] * (m + 1)
        for j in range(1, m + 1):
            if ground_truth[i - 1] == predicted[j - 1]:
                curr[j] = dp[j - 1]
            else:
                curr[j] = 1 + min(dp[j], curr[j - 1], dp[j - 1])
        dp = curr

    return round(dp[m] / len(ground_truth), 4)


def compute_word_error_rate(predicted: str, ground_truth: str) -> float:
    """Computes Word Error Rate (WER). 0.0 is perfect."""
    gt_words = ground_truth.split()
    pred_words = predicted.split()
    if not gt_words:
        return 0.0

    n, m = len(gt_words), len(pred_words)
    dp = list(range(m + 1))
    for i in range(1, n + 1):
        curr = [i] * (m + 1)
        for j in range(1, m + 1):
            if gt_words[i - 1] == pred_words[j - 1]:
                curr[j] = dp[j - 1]
            else:
                curr[j] = 1 + min(dp[j], curr[j - 1], dp[j - 1])
        dp = curr

    return round(dp[m] / len(gt_words), 4)
