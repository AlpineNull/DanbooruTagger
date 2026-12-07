"""Local, opt-in feedback; no images, filenames, settings or credentials."""
from __future__ import annotations
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

BUCKETS = ('high', 'medium', 'low')
# Only structured tagging data may be included, never an arbitrary settings dict,
# source URL, diagnostic filename or raw exception message.
ANALYSIS_FIELDS = frozenset({
    'model_return_threshold', 'raw_scores_by_category', 'enabled_categories',
    'auto_filtered_tags', 'below_lowest_tags', 'cleanup_input_tags',
    'cleanup_output_tags', 'deprecated_removed', 'implied_removed',
    'alias_replacements', 'blacklist_removed', 'rule_removed',
    'near_threshold_tags', 'related_characters', 'cooccurring_characters',
    'unknown_tags', 'greyscale_tags', 'conflict_warnings',
    'copyright_warnings', 'translation_suggestions', 'character_coverage',
    'timings_seconds',
})


def parse_edited_tags(outputs):
    return list(dict.fromkeys(tag for bucket in BUCKETS
                              for tag in str(outputs.get(bucket, '')).split()))


def parse_tag_text(text):
    return list(dict.fromkeys(str(text).split()))


def image_sha256(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as src:
        for block in iter(lambda: src.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def build_feedback_record(image_path, original_tags, edited_buckets=None, *,
                          reviewed_tags_text=None, tag_scores=None, thresholds=None,
                          app_version='', model_id='', image_digest=None, analysis=None):
    original_tags = list(dict.fromkeys(original_tags))
    if reviewed_tags_text is None and edited_buckets is None:
        raise ValueError('Provide reviewed_tags_text or edited_buckets')
    final_tags = (parse_tag_text(reviewed_tags_text) if reviewed_tags_text is not None
                  else parse_edited_tags(edited_buckets))
    if not final_tags:
        raise ValueError('Final tag list is empty')
    digest = image_digest if image_digest is not None else image_sha256(image_path)
    if not isinstance(digest, str) or not re.fullmatch(r'[0-9a-f]{64}', digest):
        raise ValueError('Invalid image SHA-256')
    original_set, final_set = set(original_tags), set(final_tags)
    scores = tag_scores or {}
    record = {
        'schema_version': 2,
        'created_at': datetime.now(timezone.utc).isoformat(),
        'image_sha256': digest,
        'app_version': str(app_version),
        'model_id': str(model_id),
        'thresholds': {key: float(val) for key, val in (thresholds or {}).items() if key in BUCKETS},
        'initial_tags': original_tags,
        'initial_confidences': {tag: float(scores[tag]) for tag in original_tags if tag in scores},
        'reviewed_tags': final_tags,
        'added': [tag for tag in final_tags if tag not in original_set],
        'removed': [tag for tag in original_tags if tag not in final_set],
        'review_source': 'final_list' if reviewed_tags_text is not None else 'buckets',
        'reviewed_buckets': ({bucket: str(edited_buckets.get(bucket, '')).strip() for bucket in BUCKETS}
                             if reviewed_tags_text is None else None),
        'analysis': {k: v for k, v in (analysis or {}).items() if k in ANALYSIS_FIELDS},
    }
    # Snapshot nested lists/dicts; also reject non-JSON values and NaN.
    return json.loads(json.dumps(record, ensure_ascii=False, allow_nan=False))


def append_feedback(file_path, record):
    path = Path(file_path)
    payload = json.dumps(record, ensure_ascii=False, separators=(',', ':'), allow_nan=False)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a', encoding='utf-8', newline='\n') as dest:
        dest.write(payload + '\n')
    return path
