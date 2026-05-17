from pathlib import Path

from src.data_processor import NewsDataProcessor, create_sample_dataset


def test_clean_text_removes_html_url_and_extra_spaces():
    processor = NewsDataProcessor()

    cleaned = processor.clean_text("<p>人工智能</p>  https://example.com   改变生活")

    assert "http" not in cleaned
    assert "<p>" not in cleaned
    assert "人工智能" in cleaned
    assert "改变生活" in cleaned


def test_create_sample_dataset_writes_expected_shape(tmp_path: Path):
    output = tmp_path / "news.json"

    create_sample_dataset(str(output), num_samples=12)
    data = processor = NewsDataProcessor().load_json_data(str(output))

    assert len(data) == 12
    assert {"title", "content", "category", "full_text"} <= set(data[0])
