"""Evaluate the user-supplied detector unchanged on streamed EyeBlink8 videos."""
from replay import CONSTANTS, load_detector, replay_frame, prediction_from_status
from sklearn.metrics import (accuracy_score, balanced_accuracy_score,
                             classification_report, confusion_matrix, f1_score, roc_curve,
                             roc_auc_score, precision_recall_curve, average_precision_score)
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import argparse
import hashlib
import json
from pathlib import Path
import resource
import sys
import shutil
import time
import urllib.request
import zipfile

import cv2
import matplotlib
matplotlib.use('Agg')


URL = 'https://www.blinkingmatters.com/files/upload/research/eyeblink8.zip'
CLASSES = ['closed', 'partial', 'open']
VIDEO_IDS = {'1', '2', '3', '4', '8', '9', '10', '11'}


def download_dataset(directory):
    directory.mkdir(parents=True, exist_ok=True)
    archive = directory / 'eyeblink8.zip'
    if not archive.exists():
        temporary = archive.with_suffix('.download')
        print('Downloading EyeBlink8 (~299 MiB). Videos stay on disk.', flush=True)
        try:
            with urllib.request.urlopen(URL, timeout=60) as response, temporary.open('wb') as output:
                shutil.copyfileobj(response, output, length=1024 * 1024)
            with zipfile.ZipFile(temporary) as check:
                bad = check.testzip()
                if bad:
                    raise ValueError(f'Corrupt archive member: {bad}')
            temporary.replace(archive)
        finally:
            temporary.unlink(missing_ok=True)
    with zipfile.ZipFile(archive) as source:
        root = directory.resolve()
        for member in source.infolist():
            target = (root / member.filename).resolve()
            if not target.is_relative_to(root):
                raise ValueError('Unsafe path in dataset archive')
            if member.is_dir():
                target.mkdir(parents=True, exist_ok=True)
            elif not target.exists() or target.stat().st_size != member.file_size:
                target.parent.mkdir(parents=True, exist_ok=True)
                with source.open(member) as incoming, target.open('wb') as output:
                    shutil.copyfileobj(incoming, output, length=1024 * 1024)
    return directory


def read_annotations(path):
    annotations = {}
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or not line[0].isdigit():
            continue
        fields = line.split(':')
        if len(fields) != 19:
            raise ValueError(f'Unexpected annotation schema in {path}: {line}')
        frame, blink = map(int, fields[:2])
        nf, left_closed, left_invisible, right_closed, right_invisible = fields[2:7]
        if nf not in ('X', 'N') or left_invisible not in ('X', 'N') or right_invisible not in ('X', 'N'):
            raise ValueError(f'Unknown visibility flag in {path}')
        if left_closed not in ('X', 'C') or right_closed not in ('X', 'C'):
            raise ValueError(f'Unknown closure flag in {path}')
        label, exclusion = '', ''
        if left_invisible == 'N' or right_invisible == 'N':
            exclusion = 'eye_not_visible'
        elif nf == 'N':
            exclusion = 'nonfrontal_annotation'
        elif left_closed != right_closed:
            exclusion = 'asymmetric_closure'
        elif left_closed == 'C':
            label = 'closed'
        elif blink >= 0:
            label = 'partial'
        else:
            label = 'open'
        if frame in annotations:
            raise ValueError(f'Duplicate frame ID in {path}')
        annotations[frame] = dict(
            label=label, exclusion=exclusion, blink_id=blink)
    if not annotations:
        raise ValueError(f'No annotations in {path}')
    return annotations


def extract(root, output, module, stride):
    videos = sorted(root.rglob('*.avi'),
                    key=lambda path: int(path.parent.name))
    if {video.parent.name for video in videos} != VIDEO_IDS or len(videos) != 8:
        raise ValueError(
            'Expected the eight original EyeBlink8 videos. Check --data path.')
    records = []  # Scalar measurements only
    timings = []
    for video in videos:
        video_id = video.parent.name
        annotations = read_annotations(video.with_suffix('.tag'))
        timestamps = dict(np.loadtxt(video.with_suffix('.txt')))
        capture = cv2.VideoCapture(str(video))
        if not capture.isOpened():
            raise RuntimeError(f'Cannot open {video}')
        expected_frames = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        detector = module.DrowsinessDetector()
        frame_id, processed = 0, 0
        started = time.perf_counter()
        try:
            while True:
                ok, frame = capture.read()
                if not ok:
                    break
                if frame_id % stride == 0:
                    if frame_id not in timestamps:
                        raise ValueError(
                            f'Missing timestamp for {video_id}/{frame_id}')
                    result = replay_frame(
                        module, detector, frame, float(timestamps[frame_id]))
                    annotation = annotations.get(frame_id, dict(
                        label='', exclusion='unannotated', blink_id=-1))
                    records.append(dict(video_id=video_id, frame_id=frame_id,
                                        timestamp=float(timestamps[frame_id]),
                                        **annotation, ear=result['ear'], status=result['status'],
                                        prediction=prediction_from_status(
                                            result['status']),
                                        alert=result['alert'], closed_duration=result['closed_duration'],
                                        blink_count=result['blink_count']))
                    processed += 1
                frame_id += 1
        finally:
            capture.release()
            detector.release()
        if frame_id <= max(annotations):
            raise RuntimeError(
                f'Decoding stopped before the last annotation for {video}: {frame_id} frames')
        if frame_id != expected_frames:
            print(
                f'Video {video_id}: header says {expected_frames} frames, decoded {frame_id}; all annotated IDs reached.', flush=True)
        elapsed = time.perf_counter() - started
        timings.append(dict(video_id=video_id, header_frames=expected_frames, decoded_frames=frame_id,
                            processed_frames=processed, elapsed_seconds=elapsed))
        print(
            f'Video {video_id}: {processed} frames processed in {elapsed:.1f}s', flush=True)
    data = pd.DataFrame(records)
    data.to_csv(output / 'frame_measurements.csv', index=False)
    pd.DataFrame(timings).to_csv(output / 'runtime.csv', index=False)
    return data


def plot_matrix(truth, prediction, labels, path, title, failures=False, columns=None):
    predicted_labels = columns if columns is not None else labels + \
        ['no_face'] if failures else labels
    matrix = np.array([[int(np.sum((truth == actual) & (prediction == predicted)))
                        for predicted in predicted_labels] for actual in labels])
    fig, ax = plt.subplots(figsize=(7, 5))
    image = ax.imshow(matrix, cmap='Blues')
    for row in range(len(labels)):
        for column in range(len(predicted_labels)):
            ax.text(column, row, str(matrix[row, column]), ha='center', va='center',
                    color='white' if matrix[row, column] > matrix.max() / 2 else 'black')
    ax.set(xticks=range(len(predicted_labels)), xticklabels=predicted_labels,
           yticks=range(len(labels)), yticklabels=labels,
           xlabel='Predicted state', ylabel='Annotation state', title=title)
    fig.colorbar(image, ax=ax, label='Frames')
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)
    pd.DataFrame(matrix, index=labels, columns=predicted_labels).to_csv(
        path.with_suffix('.csv'))


def binary_metrics(truth, prediction):
    tn, fp, fn, tp = confusion_matrix(truth, prediction, labels=[0, 1]).ravel()
    return dict(tn=int(tn), fp=int(fp), fn=int(fn), tp=int(tp),
                accuracy=float(accuracy_score(truth, prediction)),
                precision=float(tp / (tp + fp)) if tp + fp else 0.0,
                recall=float(tp / (tp + fn)) if tp + fn else None,
                specificity=float(tn / (tn + fp)) if tn + fp else None,
                false_positive_rate=float(fp / (tn + fp)) if tn + fp else None,
                f1=float(f1_score(truth, prediction, zero_division=0)))


def plot_curves(truth, scores, path, title, operating_point=None):
    fig, ax = plt.subplots(figsize=(7, 5))
    aucs = {}
    curve_rows = []
    for name, target, score in scores:
        if len(np.unique(target)) != 2:
            aucs[name] = None
            continue
        fpr, tpr, thresholds = roc_curve(target, score)
        value = float(roc_auc_score(target, score))
        aucs[name] = value
        ax.plot(fpr, tpr, label=f'{name} (AUC {value:.3f})')
        curve_rows.extend(dict(curve=name, fpr=float(x), tpr=float(y), threshold=float(t))
                          for x, y, t in zip(fpr, tpr, thresholds))
    ax.plot([0, 1], [0, 1], '--', color='gray')
    if operating_point is not None:
        ax.scatter(*operating_point, color='black',
                   label='Configured EAR threshold', zorder=5)
    ax.set(xlabel='False-positive rate', ylabel='True-positive rate', title=title,
           xlim=(0, 1), ylim=(0, 1.02))
    ax.legend(loc='lower right')
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)
    pd.DataFrame(curve_rows).to_csv(path.with_suffix('.csv'), index=False)
    return aucs


def report(data, output, config):
    eligible = data[data.label.isin(CLASSES)].copy()
    binary_all = eligible[eligible.label.isin(['open', 'closed'])].copy()
    binary = binary_all[binary_all.ear.notna()].copy()
    if set(binary.label) != {'open', 'closed'}:
        raise ValueError(
            'Need detected open and closed frames to calculate binary metrics.')
    target = (binary.label == 'closed').astype(int).to_numpy()
    predicted = (binary.prediction == 'closed').astype(int).to_numpy()
    metrics = binary_metrics(target, predicted)
    metrics.update(
        detector='Original user-supplied detector.py',
        threshold=float(config.EAR_THRESHOLD),
        binary_annotated_frames=len(binary_all),
        binary_detected_frames=len(binary),
        face_detection_rate=float(binary_all.ear.notna().mean()),
        end_to_end_accuracy=float(
            (binary_all.label == binary_all.prediction).mean()),
        balanced_accuracy=float(balanced_accuracy_score(target, predicted)),
        macro_f1=float(f1_score(target, predicted, average='macro')),
        classification_report=classification_report(binary.label, binary.prediction,
                                                    labels=['open', 'closed'], output_dict=True, zero_division=0))
    plot_matrix(binary.label.to_numpy(), binary.prediction.to_numpy(), ['open', 'closed'],
                output / 'confusion_matrix.png', 'Original detector, open vs closed')
    plot_matrix(binary_all.label.to_numpy(), binary_all.prediction.to_numpy(), ['open', 'closed'],
                output / 'confusion_matrix_with_failures.png', 'Original detector including face detection failures', True)
    plot_matrix(eligible.label.to_numpy(), eligible.prediction.to_numpy(), CLASSES,
                output / 'all_annotation_states.png', 'Annotation states and original detector decisions',
                columns=['closed', 'open', 'no_face'])
    metrics['roc_auc'] = plot_curves(target, [('Closed vs open', target, -binary.ear.to_numpy())],
                                     output / 'roc_curve.png', 'Original detector EAR score, open vs closed',
                                     (metrics['false_positive_rate'], metrics['recall']))['Closed vs open']
    precision, recall, _ = precision_recall_curve(
        target, -binary.ear.to_numpy())
    metrics['average_precision'] = float(
        average_precision_score(target, -binary.ear.to_numpy()))
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.plot(recall, precision)
    ax.set(xlabel='Recall', ylabel='Precision',
           title='Closed vs open, precision–recall', ylim=(0, 1.02))
    fig.tight_layout()
    fig.savefig(output / 'precision_recall.png', dpi=180)
    plt.close(fig)
    coverage = eligible.groupby('label').agg(
        total=('ear', 'size'), detected=('ear', 'count'))
    coverage['detection_rate'] = coverage.detected / coverage.total
    coverage.to_csv(output / 'detection_by_class.csv')
    eligible.to_csv(output / 'predictions.csv', index=False)
    data.exclusion.replace('', 'eligible').value_counts().to_csv(
        output / 'annotation_exclusions.csv')
    partial = eligible[eligible.label == 'partial']
    partial_detected = partial[partial.ear.notna()]
    metrics['partial_frame_observations'] = dict(
        total=len(partial), detected=len(partial_detected),
        predicted_closed=int((partial.prediction == 'closed').sum()),
        predicted_open=int((partial.prediction == 'open').sum()),
        no_face=int((partial.prediction == 'no_face').sum()))
    fig, ax = plt.subplots(figsize=(8, 5))
    for label in CLASSES:
        values = eligible.loc[(eligible.label == label)
                              & eligible.ear.notna(), 'ear']
        if len(values):
            ax.hist(values, bins=45, density=True, alpha=0.4, label=label)
    ax.axvline(config.EAR_THRESHOLD, color='black',
               linestyle='--', label='Configured threshold')
    ax.set(xlabel='Mean eye aspect ratio', ylabel='Density',
           title='EAR by annotation state')
    ax.legend()
    fig.tight_layout()
    fig.savefig(output / 'ear_distributions.png', dpi=180)
    plt.close(fig)
    rows = []
    for video_id, group in binary_all.groupby('video_id'):
        valid = group[group.ear.notna()]
        result = dict(video_id=video_id, total=len(group), detected=len(valid),
                      end_to_end_accuracy=float((group.label == group.prediction).mean()))
        if len(valid):
            result.update(binary_metrics((valid.label == 'closed').astype(int),
                                         (valid.prediction == 'closed').astype(int)))
        rows.append(result)
    pd.DataFrame(rows).to_csv(output / 'per_video_metrics.csv', index=False)
    pd.DataFrame(metrics['classification_report']).T.to_csv(
        output / 'classification_report.csv')
    (output / 'metrics.json').write_text(json.dumps(metrics, indent=2, allow_nan=False))
    summary = f'''# Original detector evaluation

Configured EAR threshold: {config.EAR_THRESHOLD}
Open/closed annotated frames: {len(binary_all)}
Detected open/closed frames: {len(binary)}
Accuracy on detected open/closed frames: {metrics['accuracy']:.2%}
Balanced accuracy: {metrics['balanced_accuracy']:.2%}
Closed-eye precision: {metrics['precision']:.4f}
Closed-eye recall: {metrics['recall']:.4f}
Closed-eye F1: {metrics['f1']:.4f}
Macro F1: {metrics['macro_f1']:.4f}
Open-eye false-positive rate: {metrics['false_positive_rate']:.4f}
ROC AUC: {metrics['roc_auc']:.4f}
End-to-end binary accuracy including detection failures: {metrics['end_to_end_accuracy']:.2%}
'''
    (output / 'SUMMARY.md').write_text(summary)
    print(summary, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=Path('data'))
    parser.add_argument('--output', type=Path,
                        default=Path('original_results'))
    parser.add_argument('--config', type=Path, required=True,
                        help='Your actual trusted config.py')
    parser.add_argument('--stride', type=int, default=1,
                        help='Use 1 for full replay; larger values are sampled diagnostics')
    parser.add_argument('--reuse-measurements', action='store_true')
    args = parser.parse_args()
    if args.stride < 1:
        parser.error('--stride must be positive')
    module, config = load_detector(args.config)
    settings = {name: getattr(config, name) for name in CONSTANTS}
    metadata = dict(
        evaluator_version=2, settings=settings, config_source=str(args.config.resolve()),
        config_sha256=hashlib.sha256(args.config.read_bytes()).hexdigest(),
        detector_sha256=hashlib.sha256(
            Path(module.__file__).read_bytes()).hexdigest(),
        stride=args.stride, videos=sorted(VIDEO_IDS), dataset_url=URL,
        prediction_source='Original returned status mapped to open/closed/no_face',
        clock='Detector module-local time.monotonic supplied with dataset frame timestamp',
        temporal_interpretation='All frames' if args.stride == 1 else 'Sampled diagnostic; intervening changes may be missed',
        fitting='None; all configuration constants fixed before evaluation',
        partial_definition='Annotated blink, neither eye fully closed; observation table only')
    metadata = json.loads(json.dumps(metadata))
    args.output.mkdir(parents=True, exist_ok=True)
    if args.reuse_measurements:
        previous = json.loads((args.output / 'run_metadata.json').read_text())
        for key in ('evaluator_version', 'settings', 'config_sha256', 'detector_sha256', 'stride'):
            if previous.get(key) != metadata[key]:
                raise ValueError(
                    f'Cached measurements differ in {key}. Use a new output directory.')
        data = pd.read_csv(args.output / 'frame_measurements.csv',
                           dtype={'video_id': str}, keep_default_na=False)
        data['ear'] = pd.to_numeric(data.ear, errors='coerce')
    else:
        if any(args.output.iterdir()):
            raise ValueError(
                'Choose an empty output directory or use --reuse-measurements.')
        root = download_dataset(args.data)
        import importlib.metadata
        metadata['versions'] = {name: importlib.metadata.version(name) for name in
                                ('mediapipe', 'numpy', 'opencv-contrib-python', 'pandas', 'scikit-learn', 'matplotlib')}
        with (root / 'eyeblink8.zip').open('rb') as archive:
            metadata['dataset_sha256'] = hashlib.file_digest(
                archive, 'sha256').hexdigest()
        (args.output / 'run_metadata.json').write_text(json.dumps(metadata, indent=2))
        data = extract(root, args.output, module, args.stride)
    report(data, args.output, config)
    peak_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    peak_mib = peak_rss / (1024 * 1024 if sys.platform == 'darwin' else 1024)
    (args.output / 'memory_usage.json').write_text(json.dumps(
        dict(peak_process_rss_mib=peak_mib, platform=sys.platform), indent=2))
    print(f'Peak process resident memory: {peak_mib:.1f} MiB', flush=True)


if __name__ == '__main__':
    main()
