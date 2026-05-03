import streamlit as st
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).parent
load_dotenv(BASE_DIR / ".env", override=True)

from downloader import download_video, get_video_info
from transcriber import transcribe, segments_to_text
from segment_extractor import extract_segments
from video_editor import create_short

st.set_page_config(page_title="YouTube Shorts Maker", layout="centered")
st.title("YouTube Shorts Maker")
st.caption("長尺YouTubeをショート動画に自動変換")

url = st.text_input("YouTube URL を入力", placeholder="https://www.youtube.com/watch?v=...")

if url and st.button("解析開始", type="primary"):
    with st.spinner("動画情報を取得中..."):
        try:
            info = get_video_info(url)
            st.session_state.video_info = info
            st.success(f"取得完了: {info['title']} ({info['duration'] // 60}分{info['duration'] % 60}秒)")
        except Exception as e:
            st.error(f"動画情報の取得に失敗しました: {e}")
            st.stop()

    with st.spinner("動画をダウンロード中..."):
        try:
            video_path = download_video(url)
            st.session_state.video_path = video_path
        except Exception as e:
            st.error(f"ダウンロードに失敗しました: {e}")
            st.stop()

    with st.spinner("文字起こし中... (数分かかる場合があります)"):
        try:
            segments = transcribe(video_path)
            st.session_state.segments = segments
        except Exception as e:
            st.error(f"文字起こしに失敗しました: {e}")
            st.stop()

    with st.spinner("見どころを抽出中..."):
        try:
            short_segments = extract_segments(segments, info["title"])
            st.session_state.short_segments = short_segments
        except Exception as e:
            st.error(f"セグメント抽出に失敗しました: {e}")
            st.stop()

if "short_segments" in st.session_state:
    st.divider()
    st.subheader("見どころ候補")

    segments = st.session_state.short_segments
    video_path = st.session_state.video_path
    transcript_segments = st.session_state.segments

    selected = []
    for i, seg in enumerate(segments):
        duration = seg.end - seg.start
        col1, col2 = st.columns([3, 1])
        with col1:
            checked = st.checkbox(
                f"**{seg.title}** ({duration:.0f}秒)",
                key=f"seg_{i}",
                value=True,
            )
            st.caption(f"{seg.start:.0f}s〜{seg.end:.0f}s | {seg.reason}")
        if checked:
            selected.append(seg)

    if selected and st.button("選択したセグメントをショートに変換", type="primary"):
        output_dir = BASE_DIR / "outputs"
        output_dir.mkdir(exist_ok=True)

        progress = st.progress(0)
        for i, seg in enumerate(selected):
            with st.spinner(f"「{seg.title}」を生成中..."):
                output_path = str(output_dir / f"short_{i+1}_{seg.title}.mp4")
                try:
                    result_path = create_short(
                        video_path, output_path,
                        seg.start, seg.end,
                        transcript_segments,
                    )
                    video_bytes = Path(result_path).read_bytes()
                    st.video(video_bytes)
                    st.download_button(
                        label=f"「{seg.title}」をダウンロード",
                        data=video_bytes,
                        file_name=Path(result_path).name,
                        mime="video/mp4",
                        key=f"dl_{i}",
                    )
                except Exception as e:
                    st.error(f"「{seg.title}」の生成に失敗: {e}")
            progress.progress((i + 1) / len(selected))

        st.success("全ショート動画の生成が完了しました！")
