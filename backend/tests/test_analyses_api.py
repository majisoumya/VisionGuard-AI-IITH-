import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.database import Base, get_db
from app.services.analysis_service import AnalysisService
from app.schemas.analysis import AnalysisCreate, DetectedIssueCreate

# In-memory test database
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

test_engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

Base.metadata.create_all(bind=test_engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_db():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    yield


def test_list_analyses_empty():
    """Verify that empty database returns zero items."""
    response = client.get("/api/v1/analyses")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 0
    assert data["page"] == 1
    assert data["items"] == []


def test_create_and_retrieve_analysis():
    """Verify creating an analysis record and fetching it via API."""
    db = TestingSessionLocal()
    
    sample_analysis = AnalysisCreate(
        original_filename="sample_circuit.png",
        stored_filename="uuid-sample_circuit.png",
        file_type="image/png",
        file_size=1048576,
        image_width=1920,
        image_height=1080,
        quality_score=84.5,
        quality_label="Good",
        overall_confidence=0.92,
        processing_time_ms=45.2,
        model_version="v1.0.0",
        image_statistics={"laplacian_var": 320.5, "mean_brightness": 128.4},
        explanation={"top_contributing_feature": "laplacian_var", "importance": 0.42},
        issues=[
            DetectedIssueCreate(
                issue_type="slight_noise",
                severity="low",
                confidence=0.78,
                score_or_measurement=24.1,
                description="Minor high-frequency sensor noise detected in dark regions."
            )
        ]
    )
    
    created = AnalysisService.create_analysis(db, sample_analysis)
    analysis_id = created.id
    db.close()

    # 1. Test listing
    list_resp = client.get("/api/v1/analyses")
    assert list_resp.status_code == 200
    list_data = list_resp.json()
    assert list_data["total"] == 1
    assert list_data["items"][0]["id"] == analysis_id
    assert list_data["items"][0]["original_filename"] == "sample_circuit.png"
    assert list_data["items"][0]["issues_count"] == 1

    # 2. Test detailed get
    detail_resp = client.get(f"/api/v1/analyses/{analysis_id}")
    assert detail_resp.status_code == 200
    detail_data = detail_resp.json()
    assert detail_data["id"] == analysis_id
    assert detail_data["quality_score"] == 84.5
    assert len(detail_data["issues"]) == 1
    assert detail_data["issues"][0]["issue_type"] == "slight_noise"
    assert detail_data["issues"][0]["severity"] == "low"
    assert detail_data["image_statistics"]["laplacian_var"] == 320.5

    # 3. Test filtering
    filter_resp = client.get("/api/v1/analyses?quality_label=Good")
    assert filter_resp.status_code == 200
    assert filter_resp.json()["total"] == 1

    nomatch_resp = client.get("/api/v1/analyses?quality_label=Poor")
    assert nomatch_resp.status_code == 200
    assert nomatch_resp.json()["total"] == 0

    # 4. Test deletion
    del_resp = client.delete(f"/api/v1/analyses/{analysis_id}")
    assert del_resp.status_code == 204

    # Verify not found after deletion
    after_del_resp = client.get(f"/api/v1/analyses/{analysis_id}")
    assert after_del_resp.status_code == 404
