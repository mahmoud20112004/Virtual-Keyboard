import os
import time

import cv2
import streamlit as st

import config
from src.calibration import load_area, save_json
from src.camera import Camera
from src.controller import Controller
from src.hand_tracker import HandTracker
from src.metrics import EvaluationSession
from src.pipeline import Pipeline
from src.system_input import SystemTyper
from src.ui.web import HEIGHT, WIDTH, keyboard_html, text_html

os.chdir(os.path.dirname(os.path.abspath(__file__)))
st.set_page_config(page_title="Virtual Keyboard", page_icon="⌨️", layout="wide")
st.markdown("<style>.block-container{padding-top:2.5rem;padding-bottom:1rem}</style>",
            unsafe_allow_html=True)

state = st.session_state
if "controller" not in state:
    state.controller = Controller(WIDTH, HEIGHT,
                                  load_area(config.CALIBRATION_PATH, config.DEFAULT_AREA))
    state.typer = SystemTyper(config.ALLOWED_TARGETS)
    state.pipeline, state.tracker, state.session, state.result = None, None, None, None
    state.pressed, state.pressed_until, state.fps = None, 0.0, 0.0
controller, typer = state.controller, state.typer


def stop_camera():
    if state.pipeline:
        state.pipeline.stop()
        state.tracker.close()
        state.pipeline, state.tracker = None, None
    controller.hand_lost()


def start_camera():
    stop_camera()
    try:
        state.tracker = HandTracker(config.MODEL_PATH)
    except Exception as error:
        state.result = f"Cannot start: {error}"
        return
    camera = Camera(config.CAMERA_INDEX, config.FRAME_WIDTH, config.FRAME_HEIGHT,
                    config.CAMERA_BACKEND, config.CAMERA_FOURCC, config.MAX_FAILED_READS)
    state.pipeline = Pipeline(camera, state.tracker, config.RECONNECT_SECONDS, idle_timeout=10)
    state.pipeline.start()


def reset_area():
    controller.area = config.DEFAULT_AREA
    controller.calibrator.active = False
    if os.path.exists(config.CALIBRATION_PATH):
        os.remove(config.CALIBRATION_PATH)


def finish_test_if_done():
    session = state.session
    if not session or not session.done:
        return
    path = os.path.join(config.RESULTS_DIR, "experiment_logs",
                        time.strftime("test_%Y%m%d_%H%M%S.csv"))
    session.save(path)
    state.result = f"Test finished: {session.summary()}  |  Saved: {path}"
    state.session = None


def missed_click():
    if state.session:
        state.session.record("", fps=state.fps, clicked=False, notes="missed")
        finish_test_if_done()


def unintended_click():
    if state.session:
        state.session.false_activation()


def press(key, captured):
    state.pressed, state.pressed_until = key, time.perf_counter() + 0.3
    if state.session:
        state.session.record(key.value, (time.perf_counter() - captured) * 1000, state.fps)
        finish_test_if_done()
    elif controller.engine.press(key, captured * 1000):
        typer.send(key)


with st.sidebar:
    st.header("Settings")
    controller.pinch.on = st.slider("Pinch sensitivity", 0.15, 0.55, config.PINCH_ON, 0.01)
    controller.pinch.off = controller.pinch.on + 0.15
    controller.smoother.alpha = st.slider("Smoothing (1 = off)", 0.1, 1.0, config.SMOOTHING, 0.05)
    controller.hover.dwell_ms = st.slider("Dwell (ms)", 0, 400, config.DWELL_MS, 10)
    controller.pinch.cooldown_ms = st.slider("Cooldown (ms)", 0, 1000, config.COOLDOWN_MS, 10)
    hands_choice = st.selectbox("Hands", ("Auto", "Right", "Left"))

    st.header("System typing")
    enable = st.toggle("Enable System Typing", key="system_typing", disabled=not typer.available,
                       help="Sends keys to Notepad only, while it is the active window.")
    if enable:
        st.warning("Keys go to Notepad while it is active. Press Esc to stop.")
        if not typer.enabled and not state.get("stopped"):
            typer.enable()
    else:
        typer.disable()
        state.stopped = False

    with st.expander("Test mode"):
        lighting = st.selectbox("Lighting", ("good", "low"))
        distance = st.selectbox("Distance", ("near", "far"))
        side_used = st.selectbox("Test hand", ("right", "left"))
        trials = st.number_input("Trials", 5, 100, 20)
        if st.button("Start test", width="stretch"):
            letters = [k.value for k in controller.keys if k.kind == "char"]
            state.session = EvaluationSession(letters, int(trials), lighting, distance, side_used)
            state.result = None
        st.button("Missed click", on_click=missed_click, width="stretch")
        st.button("Unintended click", on_click=unintended_click, width="stretch")

    with st.expander("How to use"):
        st.markdown("1. **Start Camera** and show your hands.\n"
                    "2. Point with your **index finger**.\n"
                    "3. **Pinch** thumb and index to press.\n"
                    "4. Virtual **Clear** needs two presses.\n"
                    "5. **Calibrate**: pinch top-left, then bottom-right.")


def emergency_stop():
    typer.disable()
    state.stopped = True
    state.system_typing = False


st.subheader("⌨️ Virtual Keyboard")
buttons = st.columns(6)
buttons[0].button("Start Camera", type="primary", on_click=start_camera, width="stretch")
buttons[1].button("Stop Camera", on_click=stop_camera, width="stretch")
buttons[2].button("Calibrate", on_click=controller.calibrator.start, width="stretch")
buttons[3].button("Reset Area", on_click=reset_area, width="stretch")
buttons[4].button("Clear text", on_click=controller.engine.clear, width="stretch")
buttons[5].button("EMERGENCY STOP", on_click=emergency_stop, width="stretch")

status = st.empty()
if state.result:
    st.info(state.result)
left, right = st.columns([2, 3])
with left:
    video = st.empty()
    stats_box = st.empty()
with right:
    target_box = st.empty()
    text_box = st.empty()
    keyboard_box = st.empty()
download_box = st.empty()
downloaded = {"text": None, "count": 0}


def show_download():
    if controller.engine.text == downloaded["text"]:
        return
    downloaded["text"] = controller.engine.text
    downloaded["count"] += 1
    download_box.download_button("Download text", controller.engine.text, "typed_text.txt",
                                 on_click="ignore", key=f"download_{downloaded['count']}")


def show(active):
    show_download()
    if time.perf_counter() >= state.pressed_until:
        state.pressed = None
    keyboard_box.markdown(keyboard_html(controller.keys, controller.hover_keys,
                                        controller.cursors, state.pressed,
                                        controller.pinched, active), unsafe_allow_html=True)
    text_box.markdown(text_html(controller.engine.text), unsafe_allow_html=True)
    stats = controller.engine.stats()
    stats_box.markdown(
        f"| FPS | Characters | Words | WPM |\n|:-:|:-:|:-:|:-:|\n"
        f"| **{state.fps:.0f}** | **{stats['characters']}** | **{stats['words']}** "
        f"| **{stats['wpm']}** |")
    if state.session:
        target_box.warning(f"TEST {len(state.session.rows) + 1}/{len(state.session.targets)}: "
                           f"press **{state.session.target.upper()}**")
    else:
        target_box.empty()


def process(frame, hands, captured, fps):
    state.fps = fps
    height, width = frame.shape[:2]
    x1, y1, x2, y2 = controller.area
    cv2.rectangle(frame, (int(x1 * width), int(y1 * height)),
                  (int(x2 * width), int(y2 * height)), (255, 180, 0), 2)
    for hand in hands:
        state.tracker.draw(frame, hand)
    before = controller.area
    keys = controller.update({h.side: h.points for h in hands}, width, height, captured * 1000)
    if controller.area != before:
        save_json(config.CALIBRATION_PATH, {"area": controller.area})
    for key in keys:
        press(key, captured)
    video.image(frame, channels="BGR", width="stretch")
    if controller.calibrator.active:
        status.warning(controller.calibrator.prompt)
    elif hands:
        names = " + ".join(sorted(f"{h.side} {h.score:.0%}" for h in hands))
        action = "Click" if controller.pinched or keys else "Ready"
        status.success(f"Hand detected ({names}) - {action}")
    else:
        status.error("No hand")


if not state.pipeline:
    status.info("Camera off")
    video.info("Press **Start Camera**")
    show(active=False)
else:
    show(active=True)
    while state.pipeline.is_alive():
        if typer.check_emergency():
            state.stopped = True
            st.toast("System typing stopped (Esc)")
        state.pipeline.preferred = hands_choice
        item = state.pipeline.take()
        if item:
            process(*item)
            show(active=True)
        elif state.pipeline.error:
            controller.hand_lost()
            status.error(f"Camera problem: {state.pipeline.error}")
        time.sleep(0.03)
    status.error(state.pipeline.error or "Camera stopped. Press Start Camera.")
