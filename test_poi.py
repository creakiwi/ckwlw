import cv2
import numpy as np

def find_poi_in_video(
    video_path: str,
    poi_image_path: str,
    method: str = "orb",              # "orb" or "template"
    min_match_ratio: float = 0.04,    # for ORB: good_matches / max(kp)
    ransac_reproj_thresh: float = 5.0,
    template_thresh: float = 0.75,    # for TM_CCOEFF_NORMED
    min_detection_gap_sec: float = 0.5,  # debounce to avoid spamming near-duplicates
    visualize: bool = False,
    output_annot_path: str | None = None
):
    """
    Returns list of detections: [(time_sec, bbox(x,y,w,h), score), ...]
    If output_annot_path is given, writes an annotated video.
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    w  = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h  = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    writer = None
    if output_annot_path:
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(output_annot_path, fourcc, fps, (w, h))

    poi_gray = cv2.imread(poi_image_path, cv2.IMREAD_GRAYSCALE)
    if poi_gray is None:
        raise FileNotFoundError(f"POI image not found: {poi_image_path}")
    ph, pw = poi_gray.shape[:2]

    detections = []
    last_det_time = -1e9  # far in the past

    if method == "orb":
        orb = cv2.ORB_create(4000)
        kpT, desT = orb.detectAndCompute(poi_gray, None)
        bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=False)

    frame_idx = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        time_sec = frame_idx / fps
        frame_idx += 1

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        bbox = None
        score = None
        found = False

        if method == "orb":
            kpF, desF = orb.detectAndCompute(gray, None)
            if desF is not None and desT is not None and len(kpF) > 0 and len(kpT) > 0:
                # KNN match + ratio test
                knn = bf.knnMatch(desT, desF, k=2)
                good = []
                for m, n in knn:
                    if m.distance < 0.75 * n.distance:
                        good.append(m)

                ratio = len(good) / max(len(kpT), 1)
                if ratio >= min_match_ratio and len(good) >= 4:
                    # Homography to localize
                    src_pts = np.float32([kpT[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
                    dst_pts = np.float32([kpF[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
                    H, mask = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, ransac_reproj_thresh)
                    if H is not None:
                        corners = np.float32([[0,0],[pw,0],[pw,ph],[0,ph]]).reshape(-1,1,2)
                        proj = cv2.perspectiveTransform(corners, H).reshape(-1,2)

                        x_min = max(int(np.min(proj[:,0])), 0)
                        y_min = max(int(np.min(proj[:,1])), 0)
                        x_max = min(int(np.max(proj[:,0])), w-1)
                        y_max = min(int(np.max(proj[:,1])), h-1)

                        if x_max > x_min and y_max > y_min:
                            bbox = (x_min, y_min, x_max - x_min, y_max - y_min)
                            score = float(ratio)
                            found = True

        elif method == "template":
            # Single-scale template match (fast). Use image pyramids if you need multi-scale.
            res = cv2.matchTemplate(gray, poi_gray, cv2.TM_CCOEFF_NORMED)
            minVal, maxVal, minLoc, maxLoc = cv2.minMaxLoc(res)
            if maxVal >= template_thresh:
                x, y = maxLoc
                bbox = (x, y, pw, ph)
                score = float(maxVal)
                found = True

        # Debounce near-duplicate detections
        if found and (time_sec - last_det_time) >= min_detection_gap_sec:
            detections.append((round(time_sec, 3), bbox, score))
            last_det_time = time_sec

        # Optional visualization / writing
        if visualize or writer is not None:
            vis = frame.copy()
            if found and bbox:
                x, y, bw, bh = bbox
                cv2.rectangle(vis, (x, y), (x + bw, y + bh), (0, 255, 0), 2)
                cv2.putText(vis, f"{method} score={score:.3f} t={time_sec:.2f}s",
                            (x, max(20, y-10)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,255,0), 2)
            if visualize:
                cv2.imshow("Detection", vis)
                if cv2.waitKey(1) & 0xFF == 27:  # ESC to quit early
                    break
            if writer is not None:
                writer.write(vis)

    cap.release()
    if writer is not None:
        writer.release()
    if visualize:
        cv2.destroyAllWindows()

    return detections


# ---------- Example usage ----------
if __name__ == "__main__":
    video = "server_1502.mp4"
    poi   = "test/test.png"  # the image of your point of interest

    # ORB (good for approximate / rotated / scaled)
#    dets = find_poi_in_video(
#        video,
#        poi,
#        method="orb",
#        min_match_ratio=0.03,  # tweak per content
#        visualize=True,
#        output_annot_path="server_1502_annot.mp4"
#    )
#    print("ORB detections:", dets)

    # If your footage is aligned (e.g., UI element), this can be faster:
    dets_tm = find_poi_in_video(
        video,
        poi,
        method="template",
        template_thresh=0.65,
        output_annot_path="server_1502_annot_tm.mp4",
        visualize=True
    )
    print("Template detections:", dets_tm)
