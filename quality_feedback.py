"""Conservative v0.7.4 review helpers; no network or model dependency."""
from __future__ import annotations
import math
import re

AUTO_TAGS = frozenset({
    'lowres', 'highres', 'absurdres', 'incredibly_absurdres',
    'animated', 'animated_gif', 'animated_png', 'video', 'flash', 'ugoira',
    'sound', 'non-repeating_animation',
    # Manual loop classification requires more than a single frame.
    'looping_animation',
})
CATEGORIES = ('general', 'character', 'copyright', 'meta', 'style')
HAIR_LENGTHS = ('very_short_hair', 'short_hair', 'medium_hair', 'long_hair', 'very_long_hair', 'absurdly_long_hair')
# Long/very long/absurdly long and short/very short may be implied parents.
HAIR_GROUPS = ({'very_short_hair', 'short_hair'}, {'medium_hair'}, {'long_hair', 'very_long_hair', 'absurdly_long_hair'})
FRAMING = ('portrait', 'upper_body', 'cowboy_shot', 'full_body', 'feet_out_of_frame')
COUNT_PATTERN = re.compile(r'^(\d+)\+?(girl|girls|boy|boys|other|others)$')


def raw_scores_by_category(results):
    out = {}
    for category in CATEGORIES:
        scores = results.get(category, {}) or {}
        if not isinstance(scores, dict):
            continue
        row = {}
        for tag, value in scores.items():
            tag = '_'.join(str(tag).strip().split())
            if not tag or tag.startswith('rating:'):
                continue
            try:
                score = float(value)
            except (ValueError, TypeError, OverflowError):
                continue
            if math.isfinite(score):
                row[tag] = max(score, row.get(tag, score))
        out[category] = row
    return out


def subject_counts(tags):
    counts = {k: set() for k in ('girl', 'boy', 'other')}
    for tag in tags:
        m = COUNT_PATTERN.fullmatch(tag)
        if m:
            counts[m.group(2).rstrip('s')].add(int(m.group(1)))
        elif tag in ('multiple_girls', 'multiple_boys', 'multiple_others'):
            # multiple_... is a lower bound, not an exact count.
            continue
    return counts


def multiple_subjects_or_views(tags):
    counts = subject_counts(tags)
    return (sum(max(v, default=0) for v in counts.values()) > 1
            or bool(set(tags) & {'multiple_girls','multiple_boys','multiple_others',
                                'multiple_views','comic','multiple_persona','multiple_personas'})
            or any(t.endswith('koma') for t in tags))


def extra_conflict_warnings(tags, tag_info=None):
    tags = set(tags)
    warnings = []
    counts = subject_counts(tags)
    for kind, values in counts.items():
        if len(values) > 1 and not (tags & {'comic', 'multiple_views'} or any(t.endswith('koma') for t in tags)):
            warnings.append('liczba postaci: ' + ' / '.join(sorted(t for t in tags if (m := COUNT_PATTERN.fullmatch(t)) and m.group(2).rstrip('s') == kind)))
    total = sum(max(v, default=0) for v in counts.values())
    if 'solo' in tags and total > 1 and not any(max(v, default=0) > 1 for v in counts.values()):
        warnings.append('solo / różne tagi liczby postaci')
    if not multiple_subjects_or_views(tags):
        framing = [tag for tag in FRAMING if tag in tags]
        if len(framing) > 1:
            warnings.append('kadrowanie: ' + ' / '.join(framing))
        groups = [g for g in HAIR_GROUPS if tags & g]
        if len(groups) > 1:
            warnings.append('długość włosów: ' + ' / '.join(t for t in HAIR_LENGTHS if t in tags))
        if 'closed_mouth' in tags and tags & {'open_mouth', 'parted_lips'}:
            warnings.append('usta: ' + ' / '.join(t for t in ('closed_mouth','open_mouth','parted_lips') if t in tags))
        elif {'open_mouth','parted_lips'} <= tags:
            warnings.append('usta: open_mouth / parted_lips')
        coat = sorted(t for t in tags if t == 'coat' or t.endswith('_coat'))
        jacket = sorted(t for t in tags if t == 'jacket' or t.endswith('_jacket'))
        if coat and jacket:
            warnings.append('okrycie (możliwe warstwy): ' + ' / '.join(coat+jacket))
    if {'artist_name', 'signature'} <= tags:
        warnings.append('podpis: artist_name / signature (sprawdź, czy oba są widoczne)')
    if 'original' in tags and not multiple_subjects_or_views(tags):
        copyright = sorted(t for t in tags if t != 'original' and (tag_info or {}).get(t, {}).get('category') == 3 and (tag_info or {}).get(t, {}).get('exists'))
        if copyright:
            warnings.append('original / ' + ' / '.join(copyright))
    return warnings
