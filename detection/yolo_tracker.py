
from ultralytics import YOLO
from detection.schemas import ObservedObject


class YOLOByteTrackDetector:
    """Detect and track relevant objects using YOLO11n and ByteTrack."""

    VEHICLE_CLASSES = {1, 2, 3, 5, 7}
    ANIMAL_CLASSES = {14, 15, 16, 17, 18, 19, 20, 21, 22, 23}

    # Person, bicycle, car, motorcycle, bus, truck and animals.
    DETECT_CLASSES = [
        0, 1, 2, 3, 5, 7,
        14, 15, 16, 17, 18, 19, 20, 21, 22, 23
    ]

    def __init__(self, model_path="yolo11n.pt"):
        self.model = YOLO(model_path)

    def detect(self, image_path: str) -> list[ObservedObject]:
        results = self.model.track(
        source=image_path,
        persist=True,
        tracker="bytetrack_custom.yaml",
        imgsz=640,
        conf=0.20,
        device="cpu",
        classes=self.DETECT_CLASSES,                         
        verbose=False,
    )

        objects = []

        for result in results:
            boxes = result.boxes

            if boxes is None or len(boxes) == 0:
                print(f"No detections: {image_path}")
                continue

            detected_labels = [
                self.model.names[int(class_id)]
                for class_id in boxes.cls
            ]

            print(
                f"{image_path} | "
                f"Detections: {len(boxes)} | "
                f"Objects: {detected_labels}"
            )

            height, width = result.orig_shape

            xyxy = boxes.xyxy.cpu().tolist()
            class_ids = boxes.cls.int().cpu().tolist()
            confidences = boxes.conf.cpu().tolist()

            track_ids = (
                boxes.id.int().cpu().tolist()
                if boxes.id is not None
                else [None] * len(boxes)
            )

            for bbox, class_id, confidence, track_id in zip(
                xyxy, class_ids, confidences, track_ids
            ):
                if class_id == 0:
                    object_type = "person"
                elif class_id in self.VEHICLE_CLASSES:
                    object_type = "vehicle"
                elif class_id in self.ANIMAL_CLASSES:
                    object_type = "animal"
                else:
                    object_type = "other"

                x1, y1, x2, y2 = bbox

                normalized_bbox = [
                    max(0.0, min(1.0, x1 / width)),
                    max(0.0, min(1.0, y1 / height)),
                    max(0.0, min(1.0, x2 / width)),
                    max(0.0, min(1.0, y2 / height)),
                ]

                label = self.model.names[class_id]

                objects.append(
                    ObservedObject(
                        object_type=object_type,
                        activity="detected",
                        zone="unknown",
                        description=f"{label} detected by YOLO11n",
                        bbox=normalized_bbox,
                        track_id=str(track_id) if track_id is not None else None,
                        confidence=float(confidence),
                    )
                )

        return objects
