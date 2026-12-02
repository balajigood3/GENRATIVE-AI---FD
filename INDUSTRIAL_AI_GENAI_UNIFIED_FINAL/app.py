import json
import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import plotly.express as px
from datetime import datetime, timezone
from pathlib import Path
import os
import sys

root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
for folder, _, files in os.walk(root_dir):
    if "db.py" in files and folder not in sys.path:
        sys.path.insert(0, folder)
        break

from db import get_connection, audit
from industrial_ai.config import load_config, save_config
from industrial_ai.db import init_db, get_connection, seed_demo_equipment
from industrial_ai.engine import process_reading, get_equipment_status
from industrial_ai.simulator import generate_demo_readings
from industrial_ai.analytics import latest_readings, alarm_frame, trend_frame, equipment_frame
from industrial_ai.predictive import train_and_validate, assess_asset, model_metrics, FEATURES
from industrial_ai.predictive_store import save_assessment, save_validation, assessments_frame
from industrial_ai.knowledge import ingest_file, retrieve_evidence
from industrial_ai.rca import build_case_report
from industrial_ai.procedure import build_troubleshooting_plan
from industrial_ai.case_store import save_chunks, load_chunks, save_case, cases_frame
from industrial_ai.vision import image_metadata, visual_features, heuristic_surface_screen, ocr_image, compare_drawings, save_ocr_evidence, suggest_equipment_categories
from industrial_ai.digital_twin import build_asset_graph, graph_neighbors, twin_snapshot
from industrial_ai.visual_store import init_visual_tables, relationships_frame, replace_demo_relationships, visual_evidence_frame
from industrial_ai.supply_chain import classify_stock, calculate_reorder_policy, estimate_safety_stock, criticality_score, assess_bom_compatibility, score_vendor, create_purchase_requisition_draft, inventory_readiness
from industrial_ai.quality import individuals_control_chart, process_capability, defect_pareto, sigma_level_from_dpmo, create_ncr, create_capa, evaluate_itp_checkpoint, welding_visual_observation
from industrial_ai.knowledge_graph import ENTITY_TYPES, RELATION_TYPES, create_entity, create_relationship, create_evidence_provenance, create_decision_record, init_knowledge_store, add_entity, add_relationship, add_evidence, add_decision, search_entities, graph_neighbors as kg_graph_neighbors, list_decisions, lineage_for_subject, graph_summary
from industrial_ai.enterprise_ops import validate_site_snapshot, enterprise_rollup, benchmark_sites, score_strategic_scenario, create_enterprise_action, transition_workflow, prioritize_action, executive_brief
from industrial_ai.enterprise_ops_store import init_ops_store, save_workflow, list_workflows, update_workflow_status, list_workflow_events
from industrial_ai.governance import calculate_esg_kpi, calculate_scope_inventory, assess_materiality, create_regulatory_obligation, create_evidence_record, create_audit_finding, track_sustainability_initiative, create_management_review_record
from industrial_ai.environment import calculate_emissions, calculate_ghg_activity, calculate_water_intensity, assess_effluent_sample, waste_manifest_record, environmental_incident_screen, create_environmental_audit_action
from industrial_ai.research_intelligence import (SOURCE_TYPES, EVIDENCE_LEVELS, init_research_store,
    create_source_record, add_source, list_sources, create_literature_synthesis, create_knowledge_gap,
    create_innovation_opportunity, create_experiment_plan, save_artifact, list_artifacts, research_summary)
from industrial_ai.release_governance import (PHASES as RELEASE_PHASES, ARTIFACT_TYPES as RELEASE_ARTIFACT_TYPES,
    init_release_store, create_artifact as create_release_artifact, save_artifact as save_release_artifact,
    list_artifacts as list_release_artifacts, transition_artifact as transition_release_artifact,
    release_summary, release_gate_report, export_release_bundle)
from industrial_ai.validation_lifecycle import (VALIDATION_TYPES, REVIEW_STATUSES, TRANSFER_SECTIONS,
    PILOT_GATES, LIFECYCLE_STAGES, init_validation_store, create_validation_record, add_validation_record,
    update_validation_status, list_validation_records, create_transfer_package, save_transfer_package,
    list_transfer_packages, create_pilot, save_pilot, list_pilots, update_pilot_gate,
    transition_pilot, lifecycle_history, validation_summary)

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

BASE = Path(__file__).parent
DB_PATH = BASE / "data" / "industrial_ai.db"
CONFIG_PATH = BASE / "config" / "equipment_limits.yaml"
OPS_DB_PATH = BASE / "data" / "enterprise_ops.db"
KNOWLEDGE_GRAPH_DB_PATH = BASE / "data" / "enterprise_knowledge_graph.db"
RESEARCH_DB_PATH = BASE / "data" / "enterprise_research_intelligence.db"
VALIDATION_DB_PATH = BASE / "data" / "engineering_validation_lifecycle.db"
RELEASE_DB_PATH = BASE / "data" / "release_governance.db"

st.set_page_config(page_title="Industrial AI GenAI – Unified Final", layout="wide")
st.title("Industrial AI GenAI – Unified Industrial Intelligence Platform")
st.caption("Phases 1–24 | Release 1.0 | Streamlit + Python | Offline-first | No paid API keys")

init_db(DB_PATH)
init_ops_store(OPS_DB_PATH)
init_knowledge_store(KNOWLEDGE_GRAPH_DB_PATH)
init_research_store(RESEARCH_DB_PATH)
init_validation_store(VALIDATION_DB_PATH)
init_release_store(RELEASE_DB_PATH)
init_visual_tables(DB_PATH)
config = load_config(CONFIG_PATH)
seed_demo_equipment(DB_PATH, config)

config = load_config(CONFIG_PATH)
st.sidebar.header("Navigation")
page = st.sidebar.radio(
    "பக்கம் / Page",
    ["Plant Overview", "Equipment Registry", "Live Monitoring", "Alarm Management",
     "Trend Analysis", "Predictive Maintenance", "Model Validation",
     "Troubleshooting & RCA", "Technical Documents", "Multimodal Vision",
     "Digital Twin", "Process & Energy Optimization", "Reliability & Asset Integrity", "Process Safety & Emergency Readiness", "Enterprise Multi-Agent Intelligence", "Workforce & Operator Assistance", "Supply Chain & Spare Parts Intelligence", "Quality Engineering & QA Intelligence", "Environmental & Emissions Intelligence", "Enterprise ESG & Governance Intelligence", "Enterprise Digital Operations Command Center", "Enterprise Knowledge Graph & Decision Lineage", "Autonomous Research Intelligence", "Engineering Validation & Pilot Lifecycle", "Release 1.0 Governance Center", "Engineering Limits", "System Information"]
)

st.sidebar.divider()
st.sidebar.caption("Demo simulator values are synthetic and are not plant operating limits.")
if st.sidebar.button("Generate demo readings", use_container_width=True):
    readings = generate_demo_readings(config)
    for r in readings:
        process_reading(DB_PATH, r, config)
    st.sidebar.success(f"{len(readings)} demo readings processed.")
    st.rerun()

if page == "Predictive Maintenance":
    st.subheader("Predictive Maintenance / முன்கணிப்பு பராமரிப்பு")
    st.warning("இங்கு காட்டப்படும் model synthetic demo data-ல் பயிற்றுவிக்கப்பட்டது. உண்மையான asset failure prediction-க்கு பயன்படுத்த வேண்டாம்.")
    model_dir = BASE / "models"
    if st.button("Train / refresh local demo models"):
        with st.spinner("Local synthetic dataset-ல் models பயிற்றுவிக்கப்படுகிறது..."):
            _, _, metrics = train_and_validate(model_dir)
            save_validation(DB_PATH, metrics)
        st.success("Demo models trained. Synthetic validation metrics மட்டும்.")
    metric_data = model_metrics(model_dir)
    
    if metric_data:
        st.markdown("#### Model validation snapshot")
        m1, m2, m3 = st.columns(3)
        m1.metric("Classifier accuracy", f"{metric_data['classification']['accuracy']:.3f}")
        m2.metric("RUL MAE (hours)", f"{metric_data['rul_regression']['mae_hours']:.1f}")
        m3.metric("RUL R²", f"{metric_data['rul_regression']['r2']:.3f}")
    st.markdown("#### Asset assessment input")
    eq = equipment_frame(DB_PATH)
    equipment_id = st.selectbox("Equipment ID", eq["equipment_id"].tolist() if not eq.empty else ["P-101"])
    asset_type = st.selectbox("Asset type", ["pump", "motor", "transformer", "turbine", "generator", "compressor", "bearing"])
    defaults = {
        "vibration_mm_s": 2.5, "bearing_temp_c": 60.0, "winding_temp_c": 75.0,
        "current_pct": 70.0, "load_pct": 70.0, "runtime_hours": 12000.0,
        "starts_per_day": 4.0, "lubricant_age_days": 20.0,
        "temperature_rise_rate": 0.1
    }
    features = {}
    cols = st.columns(3)
    for i, feature in enumerate(FEATURES):
        with cols[i % 3]:
            features[feature] = st.number_input(feature, value=float(defaults[feature]), key=f"pred_{feature}")
    if st.button("Run local predictive assessment"):
        result = assess_asset(features, asset_type, model_dir)
        save_assessment(DB_PATH, equipment_id, result, features)
        st.session_state["last_predictive_result"] = result
    result = st.session_state.get("last_predictive_result")
    if result:
        a, b, c = st.columns(3)
        a.metric("Failure probability – next 30 days", f"{result['failure_probability_30d']:.1%}")
        b.metric("Estimated RUL", f"{result['estimated_rul_hours']:.0f} hours")
        c.metric("Model risk band", result["risk_band"])
        st.caption(result["disclaimer"])
    history = assessments_frame(DB_PATH)
    st.markdown("#### Assessment history")
    st.dataframe(history, use_container_width=True, hide_index=True)

elif page == "Model Validation":
    st.subheader("Model Validation / மாதிரி சரிபார்ப்பு")
    st.warning("Synthetic data metrics demonstrate the ML pipeline only. They do not establish real-world accuracy, calibration, generalization or safe maintenance intervals.")
    metric_data = model_metrics(BASE / "models")
    if not metric_data:
        st.info("முதலில் Predictive Maintenance பக்கத்தில் demo model train செய்யவும்.")
    else:
        st.json(metric_data)
        st.markdown("#### Validation requirements before site use")
        st.markdown("""
        - Asset-level and time-based train/test separation; avoid leakage.
        - Validate on real, labeled failure and censored survival data.
        - Report precision, recall, F1, PR-AUC, calibration and confusion matrix.
        - RUL evaluation: MAE/RMSE, prediction intervals and asset-specific error.
        - Compare against maintenance engineer baseline and simple rules.
        - Monitor drift, missingness, sensor quality and model version.
        - Obtain reliability engineering approval before operational use.
        """)

elif page == "Plant Overview":
    st.subheader("Plant Overview / ஆலை நிலை")
    latest = latest_readings(DB_PATH)
    alarms = alarm_frame(DB_PATH, active_only=True)
    eq = equipment_frame(DB_PATH)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Registered equipment", len(eq))
    c2.metric("Equipment with readings", latest["equipment_id"].nunique() if not latest.empty else 0)
    c3.metric("Active alarms", len(alarms))
    c4.metric("Readings stored", len(latest))
    if not latest.empty:
        st.markdown("#### Latest equipment readings")
        st.dataframe(latest, use_container_width=True, hide_index=True)
        st.markdown("#### Current status distribution")
        counts = latest.groupby("status").size().reset_index(name="count")
        st.plotly_chart(px.bar(counts, x="status", y="count", title="Latest status by parameter"), use_container_width=True)
    else:
        st.info("தரவு இல்லை. Sidebar-ல் 'Generate demo readings' அழுத்தி demo data உருவாக்கவும் அல்லது approved connector மூலம் தரவு வழங்கவும்.")
    st.markdown("#### Active alarms")
    st.dataframe(alarms, use_container_width=True, hide_index=True)

elif page == "Equipment Registry":
    st.subheader("Equipment Registry / உபகரணப் பதிவு")
    eq = equipment_frame(DB_PATH)
    st.dataframe(eq, use_container_width=True, hide_index=True)
    st.info("புதிய equipment சேர்ப்பதற்கு database seed/configuration workflow பயன்படுத்தவும். ஒவ்வொரு equipment-க்கும் OEM மற்றும் site-approved engineering documents அவசியம்.")

elif page == "Live Monitoring":
    st.subheader("Live Monitoring / நிகழ்நேர கண்காணிப்பு")
    latest = latest_readings(DB_PATH)
    if latest.empty:
        st.warning("Readings இல்லை. Demo readings உருவாக்கவும் அல்லது connector அமைக்கவும்.")
    else:
        equipment_ids = sorted(latest["equipment_id"].dropna().unique().tolist())
        selected = st.selectbox("Equipment ID", equipment_ids)
        view = latest[latest["equipment_id"] == selected]
        st.dataframe(view, use_container_width=True, hide_index=True)
        for _, row in view.iterrows():
            st.write(f"**{row['parameter']}** — {row['value']} {row['unit']} — **{row['status']}**")

elif page == "Alarm Management":
    st.subheader("Alarm Management / எச்சரிக்கை மேலாண்மை")
    active_only = st.checkbox("Active alarms மட்டும்", value=True)
    alarms = alarm_frame(DB_PATH, active_only=active_only)
    st.dataframe(alarms, use_container_width=True, hide_index=True)
    if not alarms.empty:
        st.caption("Acknowledgement என்பது alarm-ஐ பதிவு செய்து பொறுப்பேற்பதற்கானது; அது fault-ஐ சரிசெய்வதோ அல்லது பாதுகாப்பு அனுமதியோ அல்ல.")
        alarm_id = st.selectbox("Alarm ID", alarms["id"].tolist())
        operator = st.text_input("Acknowledged by", value="operator")
        if st.button("Acknowledge selected alarm"):
            with get_connection(DB_PATH) as con:
                con.execute("UPDATE alarms SET acknowledged_by=?, acknowledged_at=? WHERE id=?",
                            (operator, datetime.now(timezone.utc).isoformat(), int(alarm_id)))
            st.success("Acknowledgement recorded.")
            st.rerun()

elif page == "Trend Analysis":
    st.subheader("Trend Analysis / வரலாற்றுத் தரவு")
    df = trend_frame(DB_PATH)
    if df.empty:
        st.info("Trend data இல்லை. முதலில் demo readings உருவாக்கவும்.")
    else:
        ids = sorted(df["equipment_id"].unique().tolist())
        selected = st.selectbox("Equipment", ids)
        d = df[df["equipment_id"] == selected]
        params = sorted(d["parameter"].unique().tolist())
        param = st.selectbox("Parameter", params)
        chart = d[d["parameter"] == param].sort_values("timestamp")
        st.plotly_chart(px.line(chart, x="timestamp", y="value", title=f"{selected} – {param}"), use_container_width=True)
        st.dataframe(chart.tail(100), use_container_width=True, hide_index=True)


elif page == "Technical Documents":
    st.subheader("Technical Document Intelligence / தொழில்நுட்ப ஆவண நுண்ணறிவு")
    st.info("PDF, DOCX, TXT, MD, CSV, YAML, JSON மற்றும் optional OCR image ingestion. P&ID / electrical drawing-களில் OCR/text retrieval உதவியாக மட்டுமே; இது certified drawing interpretation அல்ல.")
    uploaded = st.file_uploader("Upload OEM manual / SOP / P&ID / Electrical drawing", type=["pdf","docx","txt","md","csv","yaml","yml","json","png","jpg","jpeg","tif","tiff"])
    enable_ocr = st.checkbox("Enable local OCR for image files (requires Tesseract installed)", value=False)
    if uploaded is not None and st.button("Ingest document into local knowledge base"):
        import tempfile
        suffix = Path(uploaded.name).suffix
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(uploaded.getbuffer())
            temp_path = tmp.name
        try:
            records = ingest_file(temp_path, source_name=uploaded.name, enable_ocr=enable_ocr)
            save_chunks(DB_PATH, records)
            st.success(f"{len(records)} evidence chunks indexed locally.")
        except Exception as exc:
            st.error(f"Document ingestion failed: {exc}")
        finally:
            Path(temp_path).unlink(missing_ok=True)
    query = st.text_input("Search technical evidence", placeholder="Example: pump bearing vibration lubrication")
    if st.button("Search local documents"):
        results = retrieve_evidence(query, load_chunks(DB_PATH), top_k=8)
        if not results:
            st.warning("பொருத்தமான evidence கிடைக்கவில்லை. ஆவணங்கள் upload செய்யப்பட்டுள்ளனவா எனச் சரிபார்க்கவும்.")
        for item in results:
            st.markdown(f"**{item['source']}** | Page: {item.get('page') or 'N/A'} | Relevance: {item['relevance']:.3f}")
            st.write(item["content"])
            st.divider()
    chunks = load_chunks(DB_PATH)
    st.caption(f"Indexed evidence chunks: {len(chunks)}")

elif page == "Troubleshooting & RCA":
    st.subheader("Troubleshooting, Root Cause Analysis & Procedure Intelligence")
    st.warning("AI உருவாக்கும் காரணங்கள் hypotheses மட்டுமே. Site-approved procedure மற்றும் qualified personnel review இன்றி எந்த field action-யும் செய்யக்கூடாது.")
    eq = equipment_frame(DB_PATH)
    eq_ids = eq["equipment_id"].tolist() if not eq.empty else ["UNREGISTERED"]
    equipment_id = st.selectbox("Equipment ID", eq_ids)
    problem = st.text_input("Fault / Problem statement", "Pump vibration abnormal")
    symptoms_text = st.text_area("Observed symptoms / alarms", "Enter verified observations, timestamps and tag IDs.")
    query = st.text_input("Evidence search query", problem, key="rca_evidence_query")
    evidence = retrieve_evidence(query, load_chunks(DB_PATH), top_k=5)
    st.markdown("#### Retrieved evidence")
    if evidence:
        for item in evidence:
            st.write(f"{item['source']} | Page {item.get('page') or 'N/A'} | score {item['relevance']:.3f}")
            st.caption(item["content"])
    else:
        st.info("Indexed source evidence not found. RCA will remain unverified.")
    st.markdown("#### 5 Why Analysis")
    why_answers = [st.text_input(f"Why {i+1} – evidence-backed answer", key=f"why_{i}") for i in range(5)]
    st.markdown("#### Fishbone – potential causes")
    fish_cols = st.columns(3)
    fish_categories = {}
    for i, category in enumerate(["People","Method","Machine","Material","Measurement","Environment"]):
        with fish_cols[i % 3]:
            raw = st.text_area(category, key=f"fish_{category}", height=75)
        fish_categories[category] = [x.strip() for x in raw.splitlines() if x.strip()]
    st.markdown("#### Fault Tree")
    gate = st.selectbox("Qualitative logic gate", ["OR","AND"])
    fault_events_raw = st.text_area("Basic events (one per line)")
    st.markdown("#### Safety verification checklist")
    safety_items = [
        "Current approved site procedure identified",
        "Equipment identity and process boundary independently verified",
        "Hazard review and required permit requirements checked",
        "LOTO / isolation requirements confirmed by authorized personnel",
        "SIS / ESD / interlock status not bypassed or defeated",
        "Personnel competency and authorization confirmed",
        "Emergency response arrangements understood"
    ]
    safety_checks = {item: st.checkbox(item, key=f"safety_{i}") for i, item in enumerate(safety_items)}
    approved_ref = st.text_input("Approved OEM / site procedure reference (document + revision)")
    if st.button("Generate evidence-based draft RCA and troubleshooting report"):
        report = build_case_report(
            problem, equipment_id, [symptoms_text], evidence, safety_checks,
            why_answers, fish_categories,
            [x.strip() for x in fault_events_raw.splitlines() if x.strip()], gate
        )
        plan = build_troubleshooting_plan(
            equipment_id, problem, evidence, approved_ref,
            [k for k,v in safety_checks.items() if v]
        )
        report["troubleshooting_plan"] = plan
        save_case(DB_PATH, equipment_id, problem, report)
        st.session_state["phase4_report"] = report
    report = st.session_state.get("phase4_report")
    if report:
        st.markdown("#### Draft report")
        st.json(report)
        st.download_button("Download RCA report JSON", json.dumps(report, ensure_ascii=False, indent=2), "industrial_rca_report.json", "application/json")
    st.markdown("#### Previous cases")
    st.dataframe(cases_frame(DB_PATH), use_container_width=True, hide_index=True)
    for diagram_name, caption in [
        ("rca_fishbone_template.svg", "Generic Fishbone template – not an actual engineering drawing"),
        ("troubleshooting_safety_gate.svg", "Generic safety-gated troubleshooting workflow"),
        ("pump_fault_diagnosis_schematic.svg", "Generic pump evidence correlation schematic – not an OEM drawing"),
        ("electrical_single_line_educational.svg", "Generic electrical single-line concept – not an actual SLD")
    ]:
        svg_markup = (BASE / "assets" / "illustrations" / diagram_name).read_text(encoding="utf-8")
        st.caption(caption)
        components.html(svg_markup, height=390, scrolling=True)


elif page == "Multimodal Vision":
    st.subheader("Multimodal Engineering Drawing & Image Intelligence")
    st.warning("OCR, pixel comparison and color/texture heuristics are screening tools only. They do not certify P&ID/SLD interpretation or confirm corrosion/leakage.")
    tab1, tab2, tab3 = st.tabs(["Drawing / Image OCR", "Surface Screening", "Revision Comparison"])
    with tab1:
        up = st.file_uploader("Upload P&ID / SLD / wiring diagram / equipment image", type=["png","jpg","jpeg","bmp","tif","tiff","webp"], key="vision_img")
        drawing_type = st.selectbox("Document category", ["P&ID","Electrical SLD","Wiring Diagram","Equipment Photo","Inspection Photo","Other"])
        ocr_lang = st.text_input("Local Tesseract language", "eng")
        if up is not None:
            import tempfile
            visual_dir = BASE / "data" / "visual_uploads"
            visual_dir.mkdir(parents=True, exist_ok=True)
            safe_name = Path(up.name).name.replace(" ", "_")
            import hashlib
            digest = hashlib.sha256(up.getvalue()).hexdigest()[:12]
            img_path = visual_dir / f"{digest}_{safe_name}"
            img_path.write_bytes(up.getbuffer())
            try:
                meta = image_metadata(img_path)
                st.json(meta)
                st.json(visual_features(img_path))
                st.image(img_path, caption="Uploaded source image", use_container_width=True)
                if st.button("Run local OCR and index visual evidence"):
                    try:
                        result = ocr_image(img_path, lang=ocr_lang)
                        save_ocr_evidence(DB_PATH, up.name, img_path, result, drawing_type)
                        st.text_area("OCR extracted text", result["text"], height=180)
                        st.markdown("#### OCR-based equipment category suggestions")
                        st.json(suggest_equipment_categories(result["text"]))
                        st.success("OCR evidence saved locally and added to multimodal text retrieval. Verify every tag and symbol against controlled drawing.")
                    except Exception as exc:
                        st.error(f"OCR unavailable: {exc}. Install Tesseract and pytesseract locally.")
            finally:
                pass
    with tab2:
        insp = st.file_uploader("Upload equipment / inspection photo", type=["png","jpg","jpeg","bmp","tif","tiff","webp"], key="surface_img")
        if insp is not None:
            import tempfile
            with tempfile.NamedTemporaryFile(delete=False, suffix=Path(insp.name).suffix) as tmp:
                tmp.write(insp.getbuffer())
                img_path = tmp.name
            try:
                st.image(img_path, use_container_width=True)
                if st.button("Run preliminary surface screening"):
                    result = heuristic_surface_screen(img_path)
                    st.json(result)
                    st.warning("Potential color/texture regions require physical inspection, NDT or approved inspection methods. This result is not a corrosion or leak diagnosis.")
            finally:
                Path(img_path).unlink(missing_ok=True)
    with tab3:
        col_a, col_b = st.columns(2)
        rev_a = col_a.file_uploader("Drawing revision A", type=["png","jpg","jpeg","bmp","tif","tiff"], key="rev_a")
        rev_b = col_b.file_uploader("Drawing revision B", type=["png","jpg","jpeg","bmp","tif","tiff"], key="rev_b")
        if rev_a and rev_b and st.button("Compare drawing revisions"):
            import tempfile
            with tempfile.TemporaryDirectory() as td:
                pa, pb, po = Path(td)/("a"+Path(rev_a.name).suffix), Path(td)/("b"+Path(rev_b.name).suffix), Path(td)/"diff.png"
                pa.write_bytes(rev_a.getbuffer()); pb.write_bytes(rev_b.getbuffer())
                result, diff = compare_drawings(pa, pb, po)
                st.json(result)
                st.image(diff, caption="Pixel difference map – not semantic engineering change detection", use_container_width=True)
    st.markdown("#### Stored visual evidence")
    st.dataframe(visual_evidence_frame(DB_PATH), use_container_width=True, hide_index=True)

elif page == "Digital Twin":
    st.subheader("Industrial Asset Digital Twin & Relationship Graph")
    eq_df = equipment_frame(DB_PATH)
    latest_df = latest_readings(DB_PATH)
    alarms_df = alarm_frame(DB_PATH, active_only=True)
    eq_rows = eq_df.to_dict("records")
    latest_rows = latest_df.to_dict("records")
    alarm_rows = alarms_df.to_dict("records")
    snapshots = twin_snapshot(eq_rows, latest_rows, alarm_rows)
    st.markdown("#### Live digital-twin snapshot")
    st.dataframe(pd.DataFrame(snapshots), use_container_width=True, hide_index=True)
    st.markdown("#### Equipment relationships")
    rel_df = relationships_frame(DB_PATH)
    if rel_df.empty:
        st.info("No verified site relationships imported. Demo relationships can be loaded for UI testing only.")
        if st.button("Load synthetic demo relationships"):
            demo = [
                {"source_id":"P-101","target_id":"M-201","relationship":"DRIVEN_BY","evidence_ref":"DEMO_ONLY"},
                {"source_id":"T-301","target_id":"M-201","relationship":"SUPPLIES_POWER_TO","evidence_ref":"DEMO_ONLY"}
            ]
            replace_demo_relationships(DB_PATH, demo)
            st.rerun()
    else:
        st.dataframe(rel_df, use_container_width=True, hide_index=True)
        graph = build_asset_graph(eq_rows, rel_df.to_dict("records"))
        ids = list(graph["nodes"].keys())
        if ids:
            chosen = st.selectbox("Explore equipment relationships", ids)
            st.json({"asset": graph["nodes"][chosen], "neighbors": graph_neighbors(DB_PATH, chosen)})
        st.caption("Relationship edges must be imported from approved P&ID/SLD, asset register or engineering data and verified. Demo edges are not plant facts.")
    st.markdown("#### Twin status summary")
    if snapshots:
        summary = pd.DataFrame(snapshots).groupby("twin_status").size().reset_index(name="assets")
        st.plotly_chart(px.bar(summary, x="twin_status", y="assets", title="Equipment digital-twin status"), use_container_width=True)

elif page == "Process & Energy Optimization":
    from industrial_ai.optimization import (
        calculate_energy_kpis, estimate_production_loss,
        what_if_energy_scenario, validate_operating_envelope,
        build_recommendations,
    )
    st.subheader("Process, Energy & Production Optimization / செயல்முறை, ஆற்றல் மற்றும் உற்பத்தி மேம்பாடு")
    st.warning("இந்த module advisory மற்றும் scenario analysis மட்டுமே. எந்த setpoint, PLC/DCS logic, valve, motor அல்லது protection setting-ஐயும் மாற்றாது. Site-approved envelope மற்றும் SOP-ஐ மட்டுமே பயன்படுத்தவும்.")
    tab_energy, tab_envelope, tab_loss, tab_scenario = st.tabs([
        "Energy KPIs / ஆற்றல்", "Operating Envelope / வரம்புகள்",
        "Production Loss / உற்பத்தி இழப்பு", "What-if / மாற்றுக் கணிப்பு"])
    with tab_energy:
        st.markdown("#### Measured energy and production inputs")
        c1, c2, c3 = st.columns(3)
        energy = c1.number_input("Energy consumed (kWh)", min_value=0.0, value=1000.0)
        production = c2.number_input("Production (tonnes)", min_value=0.001, value=100.0)
        runtime = c3.number_input("Runtime (hours)", min_value=0.001, value=10.0)
        c4, c5 = st.columns(2)
        fuel_energy = c4.number_input("Fuel input energy (kWh, optional)", min_value=0.0, value=0.0)
        useful_energy = c5.number_input("Useful output energy (kWh, optional)", min_value=0.0, value=0.0)
        if st.button("Calculate energy KPIs", key="phase6_energy"):
            try:
                payload = {"energy_kwh": energy, "production_tonnes": production, "runtime_hours": runtime}
                if fuel_energy > 0:
                    payload["fuel_energy_kwh"] = fuel_energy
                    payload["useful_energy_kwh"] = useful_energy
                st.session_state["phase6_energy_kpis"] = calculate_energy_kpis(payload)
            except ValueError as exc:
                st.error(str(exc))
        if st.session_state.get("phase6_energy_kpis"):
            st.json(st.session_state["phase6_energy_kpis"])
            st.caption("Compare only like-for-like production grade, load, ambient conditions and boundary-meter definitions.")
    with tab_envelope:
        st.markdown("#### Configure an approved operating envelope")
        st.caption("Enter values copied from the current approved OEM/site document. These fields do not supply universal engineering limits.")
        tag = st.text_input("Tag / Parameter", "PROCESS-PV-001")
        unit = st.text_input("Engineering unit", "bar")
        c1, c2, c3, c4 = st.columns(4)
        min_limit = c1.number_input("Minimum allowable", value=0.0)
        normal_low = c2.number_input("Normal low", value=10.0)
        normal_high = c3.number_input("Normal high", value=20.0)
        max_limit = c4.number_input("Maximum allowable", value=30.0)
        measured = st.number_input("Measured process value", value=15.0)
        persistence = st.number_input("Approved persistence duration (seconds)", min_value=0, value=30)
        reference = st.text_input("Source document / revision / page", "Enter approved SOP/OEM reference")
        if st.button("Evaluate operating envelope", key="phase6_envelope"):
            try:
                env = {"min_limit": min_limit, "normal_low": normal_low, "normal_high": normal_high,
                       "max_limit": max_limit, "unit": unit, "persistence_seconds": int(persistence)}
                result = validate_operating_envelope({"value": measured}, env)
                st.session_state["phase6_envelope_result"] = {"tag": tag, "source": reference, **result}
            except ValueError as exc:
                st.error(str(exc))
        result = st.session_state.get("phase6_envelope_result")
        if result:
            st.json(result)
            if result["status"] == "OUTSIDE_ALLOWABLE_LIMIT":
                st.error("Outside configured allowable envelope. Follow current approved site abnormal/emergency response; notify authorized operations personnel.")
            elif result["status"] == "OUTSIDE_NORMAL_ENVELOPE":
                st.warning("Outside normal envelope. Verify sensor quality, process mode, trend and approved SOP.")
            else:
                st.success("Within entered normal envelope. This single-point check does not establish duration compliance.")
            st.dataframe(pd.DataFrame(build_recommendations({}, result["status"])), use_container_width=True, hide_index=True)
    with tab_loss:
        c1, c2, c3 = st.columns(3)
        design_rate = c1.number_input("Design rate (tonnes/hour)", min_value=0.001, value=100.0)
        actual_rate = c2.number_input("Actual rate (tonnes/hour)", min_value=0.0, value=90.0)
        downtime = c3.number_input("Downtime (hours)", min_value=0.0, value=2.0)
        if st.button("Estimate production loss", key="phase6_loss"):
            try:
                st.session_state["phase6_loss"] = estimate_production_loss({"design_rate_tph": design_rate,
                    "actual_rate_tph": actual_rate, "downtime_hours": downtime})
            except ValueError as exc:
                st.error(str(exc))
        if st.session_state.get("phase6_loss"):
            st.json(st.session_state["phase6_loss"])
    with tab_scenario:
        st.caption("Scenario only: the assumed reduction is a user-entered hypothesis, not a predicted or guaranteed saving.")
        c1, c2, c3 = st.columns(3)
        baseline = c1.number_input("Baseline energy (kWh)", min_value=0.0, value=10000.0)
        reduction = c2.number_input("Assumed reduction (%)", min_value=0.0, max_value=100.0, value=3.0)
        tariff = c3.number_input("Energy cost per kWh", min_value=0.0, value=8.0)
        if st.button("Run what-if calculation", key="phase6_scenario"):
            try:
                st.session_state["phase6_scenario"] = what_if_energy_scenario({
                    "baseline_energy_kwh": baseline, "assumed_reduction_pct": reduction,
                    "energy_cost_per_kwh": tariff})
            except ValueError as exc:
                st.error(str(exc))
        if st.session_state.get("phase6_scenario"):
            st.json(st.session_state["phase6_scenario"])
            st.info("Before any trial: perform MOC/risk review where required, check equipment limits, process safety constraints, product quality and operator authorization.")
    st.markdown("#### Phase 6 governance requirements")
    st.markdown("- Baseline data must be time-aligned, quality-flagged and reconciled to approved meters and production accounting.\n- Compare operating conditions only across equivalent product, load, ambient and equipment configurations.\n- Recommendations require process, energy, operations and safety review as applicable.\n- No automatic control write-back; approved changes remain under existing MOC, permit and operating procedures.")

elif page == "Reliability & Asset Integrity":
    from industrial_ai.reliability import (reliability_kpis, calculate_fmea_risk,
        asset_criticality, corrosion_remaining_life, maintenance_readiness)
    st.subheader("Reliability Engineering & Asset Integrity / நம்பகத்தன்மை மற்றும் சொத்து ஒருமைப்பாடு")
    st.warning("இந்தக் கணக்கீடுகள் advisory screening மட்டுமே. RBI interval, fitness-for-service, statutory inspection, safety classification அல்லது maintenance authorization-ஐ AI தீர்மானிக்காது.")
    t_kpi, t_fmea, t_critical, t_corrosion, t_readiness = st.tabs(["Reliability & OEE", "FMEA / FMECA", "Asset Criticality", "Corrosion Life", "Maintenance Readiness"])
    with t_kpi:
        st.markdown("#### Reliability data / நம்பகத்தன்மை தரவு")
        c = st.columns(3)
        operating = c[0].number_input("Operating hours", min_value=0.0, value=900.0, key="p7_op")
        failures = c[1].number_input("Verified failure count", min_value=0, value=3, key="p7_fail")
        repair = c[2].number_input("Repair hours", min_value=0.0, value=30.0, key="p7_repair")
        c = st.columns(4)
        planned = c[0].number_input("Planned production hours", min_value=0.001, value=1000.0, key="p7_plan")
        runtime = c[1].number_input("Run time hours", min_value=0.0, value=900.0, key="p7_run")
        cycle = c[2].number_input("Ideal cycle hours/unit", min_value=0.000001, value=0.01, format="%.6f", key="p7_cycle")
        total = c[3].number_input("Total units", min_value=0.0, value=80000.0, key="p7_total")
        good = st.number_input("Good units", min_value=0.0, value=78000.0, key="p7_good")
        if st.button("Calculate reliability KPIs", key="p7_calc"):
            try:
                st.session_state["p7_kpis"] = reliability_kpis({"operating_hours":operating,"failure_count":failures,"repair_hours":repair,"planned_production_time_hours":planned,"run_time_hours":runtime,"ideal_cycle_time_hours_per_unit":cycle,"total_units":total,"good_units":good})
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p7_kpis"):
            st.dataframe(pd.DataFrame([st.session_state["p7_kpis"]]), use_container_width=True, hide_index=True)
            st.caption("MTBF/MTTR depend on consistent event definitions and exposure windows. OEE requires validated planned time, ideal cycle and quality counts.")
    with t_fmea:
        st.markdown("#### Failure Mode and Effects Analysis / தோல்வி முறை மற்றும் விளைவு பகுப்பாய்வு")
        c = st.columns(3)
        sev = c[0].slider("Severity (1–10)", 1, 10, 7, key="p7_s")
        occ = c[1].slider("Occurrence (1–10)", 1, 10, 4, key="p7_o")
        det = c[2].slider("Detection (1–10)", 1, 10, 5, key="p7_d")
        mode = st.text_input("Failure mode / தோல்வி முறை", "Pump bearing degradation")
        effect = st.text_input("Effect / விளைவு", "Vibration increase and equipment availability loss")
        if st.button("Calculate FMEA RPN", key="p7_fmea"):
            try: st.session_state["p7_fmea_result"] = {"failure_mode":mode,"effect":effect,**calculate_fmea_risk(sev,occ,det)}
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p7_fmea_result"): st.json(st.session_state["p7_fmea_result"])
        st.info("RPN cannot override a high-severity safety or environmental consequence. Review severity independently; use site-approved FMEA/FMECA method.")
    with t_critical:
        st.markdown("#### Asset criticality screening / சொத்து முக்கியத்துவ மதிப்பீடு")
        st.caption("Enter site-team-agreed 0–5 ratings; illustrative weights are visible in the result.")
        c = st.columns(5)
        vals = {"safety_consequence":c[0].number_input("Safety",0,5,3,key="p7_cs"),"environmental_consequence":c[1].number_input("Environment",0,5,2,key="p7_ce"),"production_consequence":c[2].number_input("Production",0,5,4,key="p7_cp"),"financial_consequence":c[3].number_input("Financial",0,5,3,key="p7_cf"),"failure_likelihood":c[4].number_input("Likelihood",0,5,3,key="p7_cl")}
        if st.button("Assess asset criticality", key="p7_critical"):
            try: st.session_state["p7_critical_result"] = asset_criticality(vals)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p7_critical_result"): st.json(st.session_state["p7_critical_result"])
    with t_corrosion:
        st.markdown("#### Corrosion remaining-life screening / அரிப்பு மீதமுள்ள ஆயுள்")
        c = st.columns(3)
        thick = c[0].number_input("Current measured thickness (mm)", min_value=0.001, value=12.0, key="p7_thick")
        minth = c[1].number_input("Approved minimum required thickness (mm)", min_value=0.001, value=10.0, key="p7_minth")
        rate = c[2].number_input("Verified corrosion rate (mm/year)", min_value=0.0, value=0.2, key="p7_rate")
        source = st.text_input("Inspection report / method / date / source", "Enter verified inspection reference", key="p7_corr_source")
        if st.button("Calculate screening estimate", key="p7_corr"):
            try: st.session_state["p7_corr_result"] = {"source":source,**corrosion_remaining_life({"current_thickness_mm":thick,"minimum_required_thickness_mm":minth,"corrosion_rate_mm_per_year":rate})}
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p7_corr_result"): st.json(st.session_state["p7_corr_result"])
        st.warning("Not an API 579/ASME FFS assessment or RBI interval. Localised damage, uncertainty, design code, MAWP, inspection quality and qualified integrity review are mandatory.")
    with t_readiness:
        st.markdown("#### Maintenance readiness gate / பராமரிப்பு தயார்நிலை")
        checks = {"approved_scope":"Approved work scope", "permit_plan":"Permit plan reviewed", "isolation_plan":"Isolation plan independently verified", "competent_person":"Competent personnel assigned", "spares_verified":"Correct spares verified", "tools_verified":"Tools and test equipment verified", "procedure_revision_verified":"Current procedure revision verified"}
        readiness = {key: st.checkbox(label, key="p7_gate_"+key) for key,label in checks.items()}
        if st.button("Check maintenance readiness", key="p7_ready"):
            st.session_state["p7_readiness"] = maintenance_readiness(readiness)
        if st.session_state.get("p7_readiness"):
            st.json(st.session_state["p7_readiness"])
            st.caption("A READY result is only a checklist outcome. Work still requires formal permit, LOTO/isolation, risk assessment and authorized release under site rules.")
    st.markdown("#### Phase 7 governance / கட்டுப்பாடுகள்")
    st.markdown("- Use verified asset history, timestamps, work-order closure codes and measurement quality flags.\n- Establish asset-specific failure taxonomies and exposure denominators before comparing MTBF.\n- RBI and inspection intervals must be determined by applicable codes, site procedures and qualified inspectors.\n- Never use this prototype to declare equipment fit for service or defer mandatory inspection.\n- Keep all findings traceable to source records, revision, responsible engineer and approval.")

elif page == "Process Safety & Emergency Readiness":
    from industrial_ai.process_safety import (risk_screening, hazop_node_review,
        lopa_scenario_screening, bowtie_register, emergency_readiness_check, HAZOP_GUIDEWORDS)
    st.subheader("Process Safety, HAZOP, LOPA & Emergency Readiness / செயல்முறை பாதுகாப்பு")
    st.error("இந்தப் பக்கம் decision-support worksheet மட்டுமே. உண்மையான அவசரநிலையில் site emergency plan, approved alarm மற்றும் trained emergency command-ஐ உடனடியாகப் பின்பற்றவும். AI output மூலம் trip, interlock, valve, PLC அல்லது setpoint மாற்றம் செய்யக்கூடாது.")
    tab_h, tab_r, tab_l, tab_b, tab_e = st.tabs(["HAZOP / HAZID", "Risk Screening", "LOPA Worksheet", "Bow-Tie", "Emergency Readiness"])
    with tab_h:
        st.markdown("#### HAZOP node worksheet / HAZOP ஆய்வு பதிவு")
        node = st.text_input("Node / Equipment / பகுதி", "Cooling-water supply line")
        parameter = st.selectbox("Parameter", ["Flow", "Pressure", "Temperature", "Level", "Composition", "Voltage", "Speed", "Sequence", "Other"])
        guide = st.selectbox("Guideword", list(HAZOP_GUIDEWORDS.keys()))
        st.caption(HAZOP_GUIDEWORDS[guide])
        deviation = st.text_input("Deviation / விலகல்", "No cooling-water flow")
        causes = st.text_area("Possible causes (one per line)", "Pump unavailable\nUpstream isolation\nStrainer blockage")
        consequences = st.text_area("Potential consequences (one per line)", "Dependent equipment temperature rise\nProtective shutdown")
        safeguards = st.text_area("Existing safeguards – verify from controlled documents", "Approved low-flow alarm\nStandby pump arrangement")
        actions = st.text_area("Recommendations for multidisciplinary review", "Verify P&ID revision and cause/effect\nReview alarm and proof-test records")
        if st.button("Create HAZOP draft", key="p8_hazop"):
            try:
                st.session_state["p8_hazop_result"] = hazop_node_review(node, parameter, guide, deviation, causes.splitlines(), consequences.splitlines(), safeguards.splitlines(), actions.splitlines())

            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p8_hazop"):
            st.json(st.session_state["p8_hazop"])
            st.download_button("Download HAZOP draft JSON", json.dumps(st.session_state["p8_hazop"], ensure_ascii=False, indent=2), "hazop_workshop_draft.json", "application/json")
    with tab_r:
        st.markdown("#### Illustrative 5×5 risk screen")
        c1,c2=st.columns(2)
        likelihood=c1.slider("Likelihood (1–5)",1,5,3,key="p8_likelihood")
        severity=c2.slider("Severity (1–5)",1,5,4,key="p8_severity")
        if st.button("Calculate screening score", key="p8_risk"):
            st.session_state["p8_risk"] = risk_screening(likelihood,severity)
        if st.session_state.get("p8_risk"): st.json(st.session_state["p8_risk"])
        st.warning("Default bands are examples only. Replace with approved site matrix, consequence definitions and risk acceptance criteria. Safety/environmental consequence must not be averaged away by a numeric score.")
    with tab_l:
        st.markdown("#### LOPA scenario arithmetic worksheet – unverified inputs")
        freq=st.number_input("Initiating event frequency per year (verified source required)",min_value=0.0,value=0.1,format="%.8f",key="p8_freq")
        severity_label=st.selectbox("Consequence severity",["LOW","MEDIUM","HIGH","SEVERE"],index=3,key="p8_lopa_sev")
        n_layers=st.number_input("Number of claimed IPL inputs",min_value=0,max_value=5,value=1,key="p8_nipl")
        layers=[]
        for i in range(int(n_layers)):
            c1,c2=st.columns(2)
            nm=c1.text_input(f"IPL {i+1} name",f"Claimed layer {i+1}",key=f"p8_ipl_name_{i}")
            pfd=c2.number_input(f"Claimed PFD {i+1}",min_value=0.000001,max_value=1.0,value=0.1,format="%.6f",key=f"p8_ipl_pfd_{i}")
            layers.append({"name":nm,"claimed_pfd":pfd})
        if st.button("Calculate unverified screening arithmetic",key="p8_lopa"):
            try: st.session_state["p8_lopa"] = lopa_scenario_screening(freq,severity_label,layers)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p8_lopa"):
            st.json(st.session_state["p8_lopa"])
            st.error("Never use this arithmetic to assign SIL, claim IPL independence, determine proof-test intervals or accept risk. Formal competent LOPA/SIL assessment and lifecycle governance are required.")
    with tab_b:
        st.markdown("#### Bow-tie barrier register")
        top=st.text_input("Top event", "Loss of containment")
        threats=st.text_area("Threats (one per line)", "Corrosion / wall loss\nMechanical damage")
        prevent=st.text_area("Preventive barriers", "Inspection programme\nOperating envelope controls")
        cons=st.text_area("Potential consequences", "Fire / explosion\nEnvironmental release")
        mitigate=st.text_area("Mitigative barriers", "Emergency shutdown system\nFire and gas response")
        if st.button("Create bow-tie draft",key="p8_bowtie"):
            try: st.session_state["p8_bowtie"] = bowtie_register(top,threats.splitlines(),prevent.splitlines(),cons.splitlines(),mitigate.splitlines())
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p8_bowtie"):
            st.json(st.session_state["p8_bowtie"])
            st.download_button("Download bow-tie JSON",json.dumps(st.session_state["p8_bowtie"],ensure_ascii=False,indent=2),"bowtie_register_draft.json","application/json")
        svg=(BASE/"assets"/"illustrations"/"phase8_bowtie_safety.svg").read_text(encoding="utf-8")
        components.html(svg,height=390,scrolling=True)
    with tab_e:
        st.markdown("#### Emergency readiness verification checklist")
        st.warning("Not an emergency action sequence. Use the current site emergency plan and emergency command.")
        labels={"site_emergency_plan_confirmed":"Current site emergency plan identified","alarm_and_communications_confirmed":"Approved alarm and communication arrangements confirmed","muster_and_evacuation_confirmed":"Muster points and evacuation routes confirmed","emergency_team_notified_if_required":"Emergency response team notified where required","process_isolation_by_authorized_team":"Process isolation handled only by authorized team","external_response_contacts_verified":"External response contacts verified"}
        checks={k:st.checkbox(v,key=f"p8_em_{k}") for k,v in labels.items()}
        if st.button("Check emergency readiness record",key="p8_em_check"):
            st.session_state["p8_em_result"] = emergency_readiness_check(checks)
        if st.session_state.get("p8_em_result"): st.json(st.session_state["p8_em_result"])
    st.markdown("#### Phase 8 governance / பாதுகாப்பு நிர்வாகம்")
    st.markdown("- HAZOP/HAZID/LOPA/SIL work must be led and approved by competent multidisciplinary teams.\n- Use controlled P&ID, cause-and-effect, alarm rationalization, SRS and emergency-plan revisions.\n- Track action owner, due date, evidence, closure approval and MOC linkage.\n- Never bypass SIS/ESD/interlocks or write to PLC/DCS/SCADA from this application.\n- Treat all example content and demo calculations as training data, not plant limits or risk acceptance evidence.")
    st.caption("Illustrative bow-tie diagram – not a site-specific safety case.")

elif page == "Enterprise Multi-Agent Intelligence":
    from industrial_ai.agent_orchestrator import (create_incident, run_agent_analysis,
        create_action_workflow, record_human_approval, AGENTS)
    st.subheader("Enterprise Multi-Agent Industrial Intelligence / தொழிற்துறை பல்முக AI முகவர் அமைப்பு")
    st.warning("Offline deterministic specialist agents provide advisory triage only. No live control, SAP transaction, work order, PLC/DCS/SCADA/SIS/ESD write or field action is executed.")
    with st.form("phase10_incident_form"):
        c1, c2 = st.columns(2)
        plant = c1.text_input("Plant / ஆலை", "Demo Plant")
        department = c2.selectbox("Department / துறை", ["Operations", "Electrical", "Mechanical", "Process", "Instrumentation & Control", "Maintenance", "HSE", "Warehouse"])
        asset_id = c1.text_input("Equipment / Asset tag", "P-101")
        description = st.text_area("Issue description / பிரச்சினை (Tamil or English)", "Pump vibration high and bearing temperature rising")
        observations = st.text_area("Verified observations (one per line)", "Vibration trend increased\nBearing temperature reading requires validation")
        alarm_tags = st.text_area("Alarm tags / codes (one per line)", "VIB-HIGH")
        submitted = st.form_submit_button("Create incident and route to agents")
    if submitted:
        try:
            query = " ".join([description, observations, alarm_tags])
            evidence_rows = retrieve_evidence(query, load_chunks(DB_PATH), top_k=8)
            incident = create_incident(plant, department, asset_id, description, observations, alarm_tags,
                [{"source": x.get("source", "local document"), "revision": x.get("revision", "unknown"), "content": x.get("content", "")} for x in evidence_rows])
            analysis = run_agent_analysis(incident)
            st.session_state["p10_incident"] = incident
            st.session_state["p10_analysis"] = analysis
            st.session_state.pop("p10_workflow", None)
        except Exception as exc:
            st.error(f"Incident routing failed: {exc}")
    incident = st.session_state.get("p10_incident")
    analysis = st.session_state.get("p10_analysis")
    if incident and analysis:
        st.markdown("#### Agent routing / முகவர் ஒதுக்கீடு")
        st.write(" · ".join(AGENTS[k]["en"] for k in incident["selected_agents"]))
        st.caption(f"Incident: {incident['incident_id']} | Evidence: {analysis['evidence_status']}")
        if analysis["potential_escalation_terms"]:
            st.error("Potential emergency-related terms detected. " + analysis["escalation_message"])
        else:
            st.info(analysis["escalation_message"])
        for report in analysis["agent_reports"]:
            with st.expander(f"{report['name_en']} / {report['name_ta']}", expanded=True):
                st.write("Matched terms:", ", ".join(report["matched_terms"]) or "None")
                st.write("Engineer verification questions:")
                for question in report["questions_for_engineer"]:
                    st.markdown(f"- {question}")
                if report["evidence_matches"]:
                    st.write("Retrieved source evidence:")
                    for ev in report["evidence_matches"]:
                        st.caption(f"{ev['source']} | Revision: {ev['revision']} | {ev['excerpt']}")
                else:
                    st.caption("No matching indexed source passage for this agent.")
        st.markdown("#### Human-approved action tracking / மனிதர் அங்கீகரிக்கும் நடவடிக்கை பதிவு")
        with st.form("phase10_action_form"):
            action_text = st.text_area("Proposed review / maintenance task (not a control command)")
            owner = st.text_input("Responsible owner")
            due_date = st.text_input("Due date (YYYY-MM-DD)")
            source_procedure = st.text_input("Controlled SOP / OEM reference and revision")
            action_submitted = st.form_submit_button("Create approval task")
        if action_submitted:
            try:
                st.session_state["p10_workflow"] = create_action_workflow(incident, analysis, action_text, owner, due_date, source_procedure)
            except ValueError as exc:
                st.error(str(exc))
        workflow = st.session_state.get("p10_workflow")
        if workflow:
            if workflow["status"] == "BLOCKED_CONTROL_COMMAND":
                st.error("This proposed text resembles a prohibited control command. It is blocked and cannot be approved here.")
            else:
                st.json(workflow)
                approver = st.text_input("Authorized reviewer name", key="p10_approver")
                comment = st.text_input("Review comment", key="p10_comment")
                c1, c2 = st.columns(2)
                if c1.button("Approve for separate site workflow", key="p10_approve"):
                    try:
                        st.session_state["p10_workflow"] = record_human_approval(workflow, approver, True, comment)
                        st.success("Approval recorded. No operational action was executed.")
                    except ValueError as exc: st.error(str(exc))
                if c2.button("Reject task", key="p10_reject"):
                    try:
                        st.session_state["p10_workflow"] = record_human_approval(workflow, approver, False, comment)
                        st.warning("Rejection recorded.")
                    except ValueError as exc: st.error(str(exc))
                st.download_button("Download incident, agent analysis and workflow JSON",
                    json.dumps({"incident": incident, "analysis": analysis, "workflow": st.session_state["p10_workflow"]}, ensure_ascii=False, indent=2),
                    "industrial_multi_agent_case.json", "application/json")
    st.markdown("#### Agent architecture")
    st.write("Operations · Electrical · Mechanical · Process · Maintenance · Automation · Process Safety · Materials & Supply")
    st.caption("Routing uses transparent local keyword rules. It is not an LLM diagnosis. Evidence passages remain unverified until engineers check the controlled original document, equipment applicability and revision.")

elif page == "Workforce & Operator Assistance":
    from industrial_ai.workforce import (
        create_shift_handover, acknowledge_handover, evaluate_competency,
        assess_work_assignment, create_ptw_draft, create_loto_verification_draft,
        detect_schedule_conflicts, summarize_shift_backlog, REQUIRED_PTW_CHECKS,
        REQUIRED_LOTO_CHECKS,
    )
    st.subheader("Workforce Intelligence & Operator Assistance / பணியாளர் மற்றும் இயக்குநர் உதவி")
    st.warning("இவை draft records மற்றும் decision-support checks மட்டுமே. இந்தப் பயன்பாடு Permit issue செய்யாது; LOTO isolation செய்யாது; பணியை authorize செய்யாது; SAP/CMMS transaction அல்லது field action இயக்காது. Site-approved workflow மற்றும் authorized personnel கட்டாயம்.")
    tabs = st.tabs(["Shift Handover", "Competency & Allocation", "Permit-to-Work", "LOTO Record", "Job Scheduling", "Tamil/English Assistant"])
    with tabs[0]:
        st.markdown("#### Shift handover / பணி நேர ஒப்படைப்பு")
        with st.form("p11_handover_form"):
            c1,c2=st.columns(2)
            plant=c1.text_input("Plant / ஆலை", "Demo Plant")
            area=c2.text_input("Area / பகுதி", "Boiler House")
            outgoing=c1.text_input("Outgoing shift", "A")
            incoming=c2.text_input("Incoming shift", "B")
            by=c1.text_input("Handover by", "Outgoing operator")
            received=c2.text_input("Received by", "Incoming operator")
            start=c1.text_input("Shift start / handover timestamp", "2026-12-02T06:00:00+05:30")
            summary=st.text_area("Operating summary / இயக்க நிலை சுருக்கம்", "Stable operation; verify current control-room log")
            alarms=st.text_area("Active alarms (one per line)")
            abnormal=st.text_area("Abnormal conditions (one per line)")
            outstanding=st.text_area("Outstanding jobs / work orders (one per line)")
            safety=st.text_area("Safety and environment notes (one per line)")
            submit=st.form_submit_button("Create handover draft")
        if submit:
            try:
                st.session_state["p11_handover"] = create_shift_handover(plant,area,outgoing,incoming,by,received,start,summary,alarms,abnormal,outstanding,safety)
            except ValueError as exc: st.error(str(exc))
        hand=st.session_state.get("p11_handover")
        if hand:
            st.json(hand)
            receiver=st.text_input("Receiver name for acknowledgement", key="p11_receiver")
            if st.button("Record receipt acknowledgement", key="p11_ack"):
                try: st.session_state["p11_handover"] = acknowledge_handover(hand,receiver)
                except ValueError as exc: st.error(str(exc))
            st.download_button("Download handover JSON",json.dumps(st.session_state["p11_handover"],ensure_ascii=False,indent=2),"shift_handover_draft.json","application/json")
    with tabs[1]:
        st.markdown("#### Competency and task allocation screening / திறன் மற்றும் பணி ஒதுக்கீடு")
        st.caption("Enter verified competency evidence and expiry dates. The result is a supervisor-review aid, not a work authorization or legal fatigue determination.")
        worker_id=st.text_input("Worker ID", "TECH-001")
        worker_name=st.text_input("Worker name", "Technician A")
        skills_text=st.text_input("Verified skills (comma-separated)", "electrical, motor inspection")
        required_skill=st.text_input("Task required skill", "electrical")
        hours=st.number_input("Hours worked in configured rolling window",min_value=0.0,value=4.0)
        task_hours=st.number_input("Estimated task duration (hours)",min_value=0.0,value=2.0)
        threshold=st.number_input("Site-configured review threshold (hours)",min_value=0.1,value=12.0)
        available=st.checkbox("Worker marked available",value=True)
        if st.button("Screen proposed assignment",key="p11_assignment"):
            try:
                st.session_state["p11_assignment"] = assess_work_assignment(
                    {"worker_id":worker_id,"name":worker_name,"verified_skills":[x.strip() for x in skills_text.split(",") if x.strip()],"hours_worked_in_rolling_window":hours,"available":available},
                    {"task_id":"TASK-DRAFT","description":"User-entered task","required_skill":required_skill,"estimated_hours":task_hours},threshold)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p11_assignment"): st.json(st.session_state["p11_assignment"])
        st.markdown("#### Qualification validity check")
        with st.form("p11_competency_form"):
            skill=st.text_input("Competency name", "electrical")
            expiry=st.text_input("Valid until (YYYY-MM-DD)", "2027-12-31")
            verifier=st.text_input("Verified by", "Competent supervisor")
            required=st.text_input("Required skills (comma-separated)", "electrical")
            check=st.form_submit_button("Evaluate competency evidence")
        if check:
            st.session_state["p11_competency"] = evaluate_competency([{"skill":skill,"valid_until":expiry,"verified_by":verifier}], [x.strip() for x in required.split(",") if x.strip()])
        if st.session_state.get("p11_competency"): st.json(st.session_state["p11_competency"])
    with tabs[2]:
        st.markdown("#### Permit-to-Work preparation checklist / பணி அனுமதி தயாரிப்பு")
        st.error("This screen creates a draft checklist only. It cannot issue, extend, suspend or close a permit. Confined-space, hot-work, electrical and other permits must follow site PTW rules.")
        c1,c2=st.columns(2)
        ptw_plant=c1.text_input("Plant", "Demo Plant")
        ptw_area=c2.text_input("Area", "Unit 1")
        ptw_asset=c1.text_input("Asset tag", "P-101")
        ptw_type=c2.selectbox("Permit category",["Cold work","Hot work","Confined space","Electrical","Working at height","Excavation","Other"])
        ptw_desc=st.text_area("Work scope", "Describe exact task boundaries")
        ptw_issuer=st.text_input("Proposed issuer", "Issuer")
        ptw_receiver=st.text_input("Proposed receiver", "Receiver")
        ptw_ref=st.text_input("Controlled PTW/SOP reference and revision", "SITE-PTW-REV-XX")
        ptw_checks={k:st.checkbox(k.replace("_"," "),key="p11_ptw_"+k) for k in REQUIRED_PTW_CHECKS}
        ptw_notes=st.text_area("Hazard / SIMOPS / gas-test notes")
        if st.button("Create PTW preparation draft",key="p11_ptw_create"):
            try: st.session_state["p11_ptw"] = create_ptw_draft(ptw_plant,ptw_area,ptw_asset,ptw_desc,ptw_type,ptw_issuer,ptw_receiver,ptw_ref,ptw_checks,ptw_notes)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p11_ptw"):
            st.json(st.session_state["p11_ptw"])
            st.download_button("Download PTW draft JSON",json.dumps(st.session_state["p11_ptw"],ensure_ascii=False,indent=2),"ptw_preparation_draft.json","application/json")
    with tabs[3]:
        st.markdown("#### LOTO verification record preparation / ஆற்றல் தனிமைப்படுத்தல் சரிபார்ப்பு பதிவு")
        st.error("Never use this application to isolate equipment or prove zero energy. Follow the approved site-specific isolation plan. Only authorized personnel perform and independently verify the physical steps.")
        loto_asset=st.text_input("LOTO asset tag", "M-101")
        loto_ref=st.text_input("Approved isolation plan reference", "LOTO-SOP-REV-XX")
        loto_auth=st.text_input("Authorized isolator name", "Authorized person")
        loto_ver=st.text_input("Independent verifier name", "Verifier")
        energies=st.text_area("Identified energy sources (one per line)", "Electrical\nMechanical\nHydraulic / pneumatic if applicable")
        loto_checks={k:st.checkbox(k.replace("_"," "),key="p11_loto_"+k) for k in REQUIRED_LOTO_CHECKS}
        if st.button("Create LOTO verification draft",key="p11_loto_create"):
            try: st.session_state["p11_loto"] = create_loto_verification_draft(loto_asset,loto_ref,loto_auth,loto_ver,loto_checks,energies)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p11_loto"):
            st.json(st.session_state["p11_loto"])
            st.download_button("Download LOTO draft JSON",json.dumps(st.session_state["p11_loto"],ensure_ascii=False,indent=2),"loto_verification_draft.json","application/json")
    with tabs[4]:
        st.markdown("#### Maintenance job scheduling conflict check / பராமரிப்பு அட்டவணை முரண்பாடு")
        st.caption("Enter ISO timestamps with a timezone when possible. The tool detects overlapping reservations for the same named resource only.")
        jobs_text=st.text_area("Jobs as JSON", '[{"job_id":"WO-101","resource_id":"CRANE-1","start":"2026-12-02T08:00:00+05:30","end":"2026-12-02T10:00:00+05:30"},{"job_id":"WO-102","resource_id":"CRANE-1","start":"2026-12-02T09:00:00+05:30","end":"2026-12-02T11:00:00+05:30"}]',height=160)
        if st.button("Check schedule conflicts",key="p11_schedule"):
            try: st.session_state["p11_schedule_result"] = detect_schedule_conflicts(json.loads(jobs_text))
            except (ValueError,TypeError,json.JSONDecodeError) as exc: st.error(f"Invalid schedule input: {exc}")
        if "p11_schedule_result" in st.session_state: st.json({"conflicts":st.session_state["p11_schedule_result"],"status":"CONFLICTS_FOUND" if st.session_state["p11_schedule_result"] else "NO_RESOURCE_OVERLAP_FOUND"})
        st.markdown("#### Shift backlog summary")
        backlog_text=st.text_area("Backlog items as JSON", '[{"status":"open"},{"status":"overdue"},{"status":"completed"}]',height=100)
        if st.button("Summarize shift backlog",key="p11_backlog"):
            try: st.session_state["p11_backlog_result"] = summarize_shift_backlog(json.loads(backlog_text))
            except (ValueError,TypeError,json.JSONDecodeError) as exc: st.error(f"Invalid backlog input: {exc}")
        if st.session_state.get("p11_backlog_result"): st.json(st.session_state["p11_backlog_result"])
    with tabs[5]:
        st.markdown("#### Tamil + English operator assistant / தமிழ் + ஆங்கில இயக்குநர் உதவியாளர்")
        st.info("Enter a speech-to-text transcript from an approved local device, or type the operator question. This release provides text/transcript assistance; it does not claim built-in microphone capture or verified speech recognition.")
        utterance=st.text_area("Operator question / voice transcript", "Pump P-101 abnormal vibration; என்ன சரிபார்க்க வேண்டும்?")
        if st.button("Prepare operator guidance",key="p11_voice_assist"):
            keywords={"handover":["shift","handover","ஒப்படைப்பு"],"permit":["permit","ptw","அனுமதி"],"loto":["loto","isolation","தனிமைப்படுத்தல்"],"maintenance":["maintenance","work order","பராமரிப்பு"],"alarm":["alarm","அலாரம்"]}
            text_lower=utterance.lower()
            matched=[k for k,v in keywords.items() if any(term in text_lower for term in v)]
            st.session_state["p11_assist"]={"input":utterance,"matched_topics":matched or ["general"],"guidance_ta":"தற்போதைய site-approved SOP, equipment tag, alarm/event நேரம், operating mode மற்றும் உறுதிப்படுத்தப்பட்ட அளவீடுகளைச் சரிபார்க்கவும். பாதுகாப்பு சந்தேகம் இருந்தால் பணியை நிறுத்தி site escalation நடைமுறையைப் பின்பற்றவும்.","guidance_en":"Confirm the equipment tag, event timestamp, operating mode, instrument validity and current approved site procedure. Escalate safety-critical uncertainty through the site process.","status":"ADVISORY_ONLY"}
        if st.session_state.get("p11_assist"): st.json(st.session_state["p11_assist"])
    st.markdown("#### Phase 11 workflow illustration / பணிச்சுற்று விளக்கம்")
    components.html((BASE/"assets"/"illustrations"/"phase11_workforce_workflow.svg").read_text(encoding="utf-8"),height=300,scrolling=False)
    st.markdown("#### Phase 11 governance / நிர்வாகம்")
    st.markdown("- PTW and LOTO drafts are not permits, isolation certificates or evidence that equipment is safe to work on.\n- Qualification and hours checks are screening aids; confirm site rules, law, medical fitness, competence and supervisor authorization.\n- Shift records must be reconciled against the official control-room log.\n- SAP PM/MM, CMMS and payroll integrations are not live in this offline prototype; use approved export/import and role-controlled workflows only.\n- Voice assistance accepts text/transcripts; local speech recognition requires separately installed and validated models, language coverage and device approval.\n- Persisted records, identity, RBAC, tamper-evident audit and enterprise validation are required before production use.")

elif page == "Supply Chain & Spare Parts Intelligence":
    st.subheader("Supply Chain & Spare Parts Intelligence / கொள்முதல் மற்றும் உதிரிபாக நுண்ணறிவு")
    st.info("Offline decision-support prototype. All outputs are screening results or drafts; no SAP/MM/ERP transaction, stock movement, vendor award or purchase order is executed.")
    tabs = st.tabs(["Stock & Reorder", "Safety Stock", "Criticality", "BOM Compatibility", "Vendor KPIs", "Purchase Requisition Draft", "Shutdown Material Readiness"])
    with tabs[0]:
        st.markdown("#### Stock status / கையிருப்பு நிலை")
        c1,c2,c3=st.columns(3)
        on_hand=c1.number_input("On-hand quantity",min_value=0.0,value=12.0)
        minimum=c2.number_input("Approved minimum",min_value=0.0,value=10.0)
        maximum=c3.number_input("Approved maximum",min_value=0.0,value=40.0)
        if st.button("Classify stock",key="p12_stock"):
            try: st.session_state["p12_stock_result"]=classify_stock(on_hand,minimum,maximum)
            except ValueError as exc: st.error(str(exc))
        if "p12_stock_result" in st.session_state: st.success(st.session_state["p12_stock_result"])
        st.markdown("#### Reorder point / மறுகொள்முதல் புள்ளி")
        c1,c2,c3=st.columns(3)
        daily=c1.number_input("Average daily usage",min_value=0.0,value=1.0)
        lead=c2.number_input("Supplier lead time (days)",min_value=0.0,value=14.0)
        safety=c3.number_input("Approved safety stock",min_value=0.0,value=5.0)
        c1,c2,c3=st.columns(3)
        hand=c1.number_input("Physical on-hand",min_value=0.0,value=12.0)
        inbound=c2.number_input("Open purchase quantity",min_value=0.0,value=0.0)
        moq=c3.number_input("Supplier MOQ",min_value=1.0,value=1.0)
        pack=st.number_input("Pack multiple",min_value=1.0,value=1.0)
        if st.button("Calculate reorder recommendation",key="p12_reorder"):
            st.session_state["p12_reorder_result"]=calculate_reorder_policy(daily,lead,safety,hand,inbound,moq,pack)
        if st.session_state.get("p12_reorder_result"): st.json(st.session_state["p12_reorder_result"])
    with tabs[1]:
        st.markdown("#### Demand variability safety-stock estimate / பாதுகாப்பு கையிருப்பு மதிப்பீடு")
        history=st.text_area("Daily usage observations (comma-separated)", "2,1,3,2,4,2,1,3")
        c1,c2=st.columns(2)
        ss_lead=c1.number_input("Constant lead time (days)",min_value=0.0,value=14.0,key="p12_ss_lead")
        factor=c2.number_input("Service factor (approved)",min_value=0.0,value=1.65,key="p12_z")
        if st.button("Estimate safety stock",key="p12_ss"):
            try:
                vals=[float(v.strip()) for v in history.split(",") if v.strip()]
                st.session_state["p12_ss_result"]=estimate_safety_stock(vals,ss_lead,factor)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p12_ss_result"): st.json(st.session_state["p12_ss_result"])
    with tabs[2]:
        st.markdown("#### Spare part criticality screening / உதிரிபாக முக்கியத்துவ மதிப்பீடு")
        c1,c2=st.columns(2)
        safe=c1.slider("Safety impact (1–5)",1,5,3)
        prod=c2.slider("Production impact (1–5)",1,5,4)
        c1,c2=st.columns(2)
        replacement=c1.number_input("Replacement lead time (days)",min_value=0.0,value=30.0)
        redundancy=c2.selectbox("Available independent redundancy (count)",[0,1,2,3])
        if st.button("Calculate screening score",key="p12_criticality"):
            st.session_state["p12_criticality_result"]=criticality_score(safe,prod,replacement,redundancy)
        if st.session_state.get("p12_criticality_result"): st.json(st.session_state["p12_criticality_result"])
    with tabs[3]:
        st.markdown("#### BOM / OEM identity verification")
        st.warning("A text identity match is not engineering compatibility approval. Never substitute a component based on this result alone.")
        c1,c2=st.columns(2)
        with c1:
            st.markdown("**Required BOM item**")
            bm={"manufacturer":st.text_input("BOM manufacturer",key="p12_bm"),"part_number":st.text_input("BOM part number",key="p12_bp"),"equipment_model":st.text_input("BOM equipment model",key="p12_be")}
        with c2:
            st.markdown("**Candidate item**")
            ca={"manufacturer":st.text_input("Candidate manufacturer",key="p12_cm"),"part_number":st.text_input("Candidate part number",key="p12_cp"),"equipment_model":st.text_input("Candidate equipment model",key="p12_ce")}
        if st.button("Compare exact identity",key="p12_bom"): st.session_state["p12_bom_result"]=assess_bom_compatibility(bm,ca)
        if st.session_state.get("p12_bom_result"): st.json(st.session_state["p12_bom_result"])
    with tabs[4]:
        st.markdown("#### Vendor historical KPI score")
        c1,c2,c3=st.columns(3)
        ontime=c1.number_input("On-time delivery %",0.0,100.0,90.0)
        quality=c2.number_input("Quality acceptance %",0.0,100.0,95.0)
        response=c3.number_input("Responsiveness %",0.0,100.0,85.0)
        if st.button("Score vendor KPIs",key="p12_vendor"):
            try: st.session_state["p12_vendor_result"]=score_vendor(ontime,quality,response)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p12_vendor_result"): st.json(st.session_state["p12_vendor_result"])
    with tabs[5]:
        st.markdown("#### Purchase requisition preparation / கொள்முதல் கோரிக்கை வரைவு")
        st.warning("Draft only. Budget owner, procurement, technical authority and SAP workflow approvals remain mandatory.")
        item={"item_id":st.text_input("Material / item ID"),"description":st.text_input("Description"),"plant":st.text_input("Plant / storage location")}
        c1,c2=st.columns(2)
        qty=c1.number_input("Requested quantity",min_value=0.0,value=1.0)
        need=c2.text_input("Need-by date (ISO)", "2027-01-15")
        requester=st.text_input("Requester")
        justification=st.text_area("Technical justification and source work order")
        if st.button("Create requisition draft",key="p12_pr"):
            try: st.session_state["p12_pr_result"]=create_purchase_requisition_draft(item,qty,need,justification,requester)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p12_pr_result"):
            payload=json.dumps(st.session_state["p12_pr_result"],ensure_ascii=False,indent=2)
            st.json(st.session_state["p12_pr_result"])
            st.download_button("Download requisition draft JSON",payload,"purchase_requisition_draft.json","application/json")
    with tabs[6]:
        st.markdown("#### Shutdown material readiness / நிறுத்தப் பராமரிப்பு பொருள் தயார்நிலை")
        sample='[{"item_id":"GASKET-01","required_qty":4,"available_qty":6,"reserved_qty":2},{"item_id":"BEARING-02","required_qty":2,"available_qty":1,"reserved_qty":0}]'
        lines=st.text_area("Material lines as JSON",sample,height=180)
        if st.button("Check material readiness",key="p12_readiness"):
            try: st.session_state["p12_readiness_result"]=inventory_readiness(json.loads(lines))
            except (ValueError,TypeError,json.JSONDecodeError) as exc: st.error(f"Invalid input: {exc}")
        if st.session_state.get("p12_readiness_result"): st.json(st.session_state["p12_readiness_result"])
    st.markdown("#### Phase 12 governance / நிர்வாகக் கட்டுப்பாடுகள்")
    st.markdown("- Reorder points, service factors, min/max values, MOQ and lead times must come from approved site, OEM and procurement data; demo values are not recommendations.\n- BOM identity matching does not verify dimensions, metallurgy, pressure/temperature rating, hazardous-area certification or interchangeability.\n- Vendor KPI scores are descriptive and do not authorize vendor selection or contract award.\n- Requisition JSON is a draft only; no SAP MM, ERP, WMS or purchasing transaction is transmitted.\n- Validate stock accuracy, reserved quantities, shelf life, preservation, batch/serial traceability and warehouse location before shutdown readiness approval.\n- Use role-based access, approval workflows, audit records and reconciled ERP interfaces before production deployment.")

elif page == "Quality Engineering & QA Intelligence":
    st.subheader("Quality Engineering & QA Intelligence / தர பொறியியல் மற்றும் தர உறுதி நுண்ணறிவு")
    st.info("Offline quality decision-support. Use approved drawings, customer specifications, codes, ITP revisions and qualified quality authority. No automatic product release or certification is performed.")
    tabs = st.tabs(["SPC Control Chart", "Cp/Cpk & Pp/Ppk", "Defect Pareto & Six Sigma", "NCR / CAPA Drafts", "ITP Checkpoint", "Weld Visual Record"])
    with tabs[0]:
        st.markdown("#### Individuals / moving-range chart")
        st.caption("Enter sequential measurements from one suitable process stream. Rational subgrouping, run rules and autocorrelation need separate review.")
        raw = st.text_area("Measurements (comma-separated)", "10.1,10.0,10.2,10.1,10.3,10.0,10.2,10.1", key="p13_spc_values")
        multiplier = st.number_input("Control-limit multiplier", min_value=1.0, value=3.0, key="p13_spc_k")
        if st.button("Calculate SPC screening", key="p13_spc"):
            try:
                vals = [float(v.strip()) for v in raw.split(",") if v.strip()]
                st.session_state["p13_spc_result"] = individuals_control_chart(vals, multiplier)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p13_spc_result"): st.json(st.session_state["p13_spc_result"])
    with tabs[1]:
        st.markdown("#### Process capability indices")
        raw = st.text_area("Sample measurements (comma-separated)", "10.1,10.0,10.2,10.1,10.3,10.0,10.2,10.1", key="p13_cap_values")
        c1,c2=st.columns(2)
        lsl=c1.number_input("Lower specification limit (LSL)",value=9.5,key="p13_lsl")
        usl=c2.number_input("Upper specification limit (USL)",value=10.5,key="p13_usl")
        if st.button("Calculate Cp/Cpk and Pp/Ppk",key="p13_cap"):
            try: st.session_state["p13_cap_result"] = process_capability([float(v.strip()) for v in raw.split(",") if v.strip()],lsl,usl)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p13_cap_result"): st.json(st.session_state["p13_cap_result"])
    with tabs[2]:
        st.markdown("#### Defect Pareto and DPMO")
        labels=st.text_area("Defect observations (one label per line)","Porosity\nDimension\nPorosity\nSurface finish\nPorosity",key="p13_defects")
        if st.button("Build defect Pareto",key="p13_pareto"):
            st.session_state["p13_pareto_result"] = defect_pareto(labels.splitlines())
        if st.session_state.get("p13_pareto_result"): st.json(st.session_state["p13_pareto_result"])
        dpmo=st.number_input("Defects per million opportunities (DPMO)",min_value=0.0,max_value=1000000.0,value=3400.0,key="p13_dpmo")
        shift=st.number_input("Explicit sigma shift assumption",min_value=-3.0,max_value=3.0,value=1.5,key="p13_shift")
        if st.button("Calculate sigma level",key="p13_sigma"):
            try: st.session_state["p13_sigma_result"] = sigma_level_from_dpmo(dpmo,shift)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p13_sigma_result"): st.json(st.session_state["p13_sigma_result"])
    with tabs[3]:
        st.markdown("#### Non-Conformance Report / NCR draft")
        st.warning("NCR disposition, concession, repair, rework, scrap and release require authorized quality/engineering approval.")
        ncr={"ncr_id":st.text_input("NCR ID", "NCR-DRAFT-001"),"item_or_equipment":st.text_input("Item / equipment", "P-101 casing"),"description":st.text_area("Non-conformance description", "Describe objective evidence and affected quantity."),"requirement_reference":st.text_input("Drawing / specification / clause reference", "DRAWING-REV-XX"),"raised_by":st.text_input("Raised by", "Inspector"),"severity":st.selectbox("Severity screening",["MINOR","MAJOR","CRITICAL"])}
        if st.button("Create NCR draft",key="p13_ncr"):
            try: st.session_state["p13_ncr_result"] = create_ncr(ncr)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p13_ncr_result"):
            st.json(st.session_state["p13_ncr_result"])
            st.download_button("Download NCR draft JSON",json.dumps(st.session_state["p13_ncr_result"],ensure_ascii=False,indent=2),"ncr_draft.json","application/json")
        st.markdown("#### Corrective and Preventive Action / CAPA draft")
        capa={"capa_id":st.text_input("CAPA ID","CAPA-DRAFT-001"),"problem_statement":st.text_input("Problem statement","Repeated seal leakage"),"containment":st.text_area("Immediate containment","Describe controlled containment and traceability."),"root_cause_method":st.selectbox("Root-cause method",["5-Why","Fishbone","Fault Tree","8D","Other"]),"owner":st.text_input("CAPA owner","Responsible engineer"),"due_date":st.text_input("Due date (ISO)","2027-01-15")}
        if st.button("Create CAPA draft",key="p13_capa"):
            try: st.session_state["p13_capa_result"] = create_capa(capa)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p13_capa_result"):
            st.json(st.session_state["p13_capa_result"])
            st.download_button("Download CAPA draft JSON",json.dumps(st.session_state["p13_capa_result"],ensure_ascii=False,indent=2),"capa_draft.json","application/json")
    with tabs[4]:
        st.markdown("#### Inspection and Test Plan / ITP checkpoint")
        st.warning("Enter acceptance limits from the current approved ITP/customer code revision only. This utility does not release hold or witness points.")
        checkpoint={"checkpoint_id":st.text_input("Checkpoint ID","ITP-001"),"description":st.text_input("Inspection description","Dimensional check"),"acceptance_reference":st.text_input("Approved criteria reference","ITP-REV-XX / Clause"),"inspector":st.text_input("Inspector","Qualified inspector"),"lsl":st.number_input("Entered LSL",value=9.5,key="p13_itp_lsl"),"usl":st.number_input("Entered USL",value=10.5,key="p13_itp_usl")}
        measured=st.number_input("Measured value",value=10.0,key="p13_itp_measured")
        if st.button("Evaluate against entered criteria",key="p13_itp"):
            try: st.session_state["p13_itp_result"] = evaluate_itp_checkpoint(checkpoint,measured)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p13_itp_result"): st.json(st.session_state["p13_itp_result"])
    with tabs[5]:
        st.markdown("#### Weld visual observation record")
        st.info("Human-labelled visual record only. Radiography, ultrasonic, phased-array, magnetic-particle and penetrant interpretation require qualified personnel and approved procedures.")
        weld={"joint_id":st.text_input("Weld / joint ID","W-001"),"weld_process":st.text_input("Welding process","GTAW / as applicable"),"observation":st.text_area("Observed indication","Record location, dimensions, lighting and image reference."),"inspector":st.text_input("Inspector name","Qualified welding inspector"),"procedure_reference":st.text_input("WPS / inspection procedure reference","WPS-REV-XX"),"category":st.selectbox("Observation category",["UNCLASSIFIED","CRACK","POROSITY","UNDERCUT","LACK_OF_FUSION_SUSPECTED","SPATTER","PROFILE","OTHER"])}
        if st.button("Create visual observation record",key="p13_weld"):
            try: st.session_state["p13_weld_result"] = welding_visual_observation(weld)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p13_weld_result"): st.json(st.session_state["p13_weld_result"])
    st.markdown("#### Phase 13 workflow / தர உறுதி பணிச்சுற்று")
    components.html((BASE/"assets"/"illustrations"/"phase13_quality_workflow.svg").read_text(encoding="utf-8"),height=280,scrolling=False)
    st.markdown("#### Governance / நிர்வாகக் கட்டுப்பாடுகள்")
    st.markdown("- LSL/USL, acceptance criteria, sampling plans, weld acceptance limits and customer specifications must come from current approved documents; no universal limits are assumed.\n- Cp/Cpk requires a stable and representative process; the displayed calculations do not prove process stability.\n- Visual AI or human-labelled image observations do not replace qualified NDT, metrology, laboratory testing or code-based inspection.\n- NCR/CAPA outputs are drafts; disposition, effectiveness verification, concession and product release require authorized sign-off.\n- ITP checkpoint calculations do not release hold/witness points or certify compliance.\n- Before production use, implement controlled document revision, traceability, RBAC, immutable audit, validated measurement systems and customer/site approval.")


elif page == "Environmental & Emissions Intelligence":
    st.subheader("Environmental & Emissions Intelligence / சுற்றுச்சூழல் மற்றும் உமிழ்வு நுண்ணறிவு")
    st.info("Offline environmental screening. Use permit-specific limits, calibrated instruments, approved emission factors, laboratory results and current regulatory methods. This module does not certify compliance or submit regulatory returns.")
    tabs = st.tabs(["Stack Emissions", "GHG / Carbon", "Water Intensity", "Effluent Screening", "Waste Manifest Draft", "Incident Risk", "Audit Actions"])
    with tabs[0]:
        st.markdown("#### Stack / boiler emissions estimate")
        c1,c2,c3=st.columns(3)
        flow=c1.number_input("Normalized gas flow (kg/h)",min_value=0.0,value=10000.0,key="p14_flow")
        conc=c2.number_input("Pollutant concentration (mg/Nm³)",min_value=0.0,value=50.0,key="p14_conc")
        hours=c3.number_input("Operating hours",min_value=0.0,value=24.0,key="p14_hours")
        pollutant=st.selectbox("Pollutant",["NOx","SOx","Particulate matter","CO","Other"],key="p14_pollutant")
        limit=st.number_input("Entered permit limit (mg/Nm³)",min_value=0.0,value=100.0,key="p14_limit")
        if st.button("Estimate stack emissions",key="p14_emissions"):
            try: st.session_state["p14_emissions_result"]=calculate_emissions(flow,conc,hours,pollutant,limit)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p14_emissions_result"): st.json(st.session_state["p14_emissions_result"])
    with tabs[1]:
        st.markdown("#### Activity-based greenhouse gas inventory")
        c1,c2=st.columns(2)
        amount=c1.number_input("Activity amount",min_value=0.0,value=1000.0,key="p14_ghg_amount")
        factor=c2.number_input("Emission factor (kg CO₂e per unit)",min_value=0.0,value=0.5,key="p14_ghg_factor")
        unit=st.text_input("Activity unit","kWh",key="p14_ghg_unit")
        source=st.text_input("Factor source / version","Enter approved source and vintage",key="p14_ghg_source")
        if st.button("Calculate GHG estimate",key="p14_ghg"):
            try: st.session_state["p14_ghg_result"]=calculate_ghg_activity(amount,factor,unit,source)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p14_ghg_result"): st.json(st.session_state["p14_ghg_result"])
        st.caption("Define organizational boundary and Scope 1/2/3 treatment separately; example factor is not authoritative.")
    with tabs[2]:
        st.markdown("#### Water-use intensity")
        c1,c2=st.columns(2)
        water=c1.number_input("Water consumed (m³)",min_value=0.0,value=500.0,key="p14_water")
        production=c2.number_input("Production (tonnes)",min_value=0.0,value=100.0,key="p14_production")
        if st.button("Calculate water intensity",key="p14_water_calc"):
            try: st.session_state["p14_water_result"]=calculate_water_intensity(water,production)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p14_water_result"): st.json(st.session_state["p14_water_result"])
    with tabs[3]:
        st.markdown("#### Wastewater sample versus entered permit values")
        sample_raw=st.text_area("Sample JSON",'{"pH": 8.2, "TSS_mg_L": 45, "COD_mg_L": 120}',key="p14_sample")
        limits_raw=st.text_area("Permit limits JSON",'{"pH": 9.0, "TSS_mg_L": 50, "COD_mg_L": 100}',key="p14_limits")
        sample_id=st.text_input("Sample ID","WW-SAMPLE-001",key="p14_sample_id")
        if st.button("Screen effluent sample",key="p14_effluent"):
            try: st.session_state["p14_effluent_result"]=assess_effluent_sample(json.loads(sample_raw),json.loads(limits_raw),sample_id)
            except (ValueError,TypeError,json.JSONDecodeError) as exc: st.error(f"Invalid input: {exc}")
        if st.session_state.get("p14_effluent_result"): st.json(st.session_state["p14_effluent_result"])
    with tabs[4]:
        st.markdown("#### Waste tracking / manifest draft")
        waste={"waste_id":st.text_input("Waste ID","WASTE-DRAFT-001"),"waste_description":st.text_input("Waste description","Spent filter media"),"classification_reference":st.text_input("Classification reference","Enter approved classification"),"quantity":st.number_input("Quantity",min_value=0.0,value=10.0),"unit":st.text_input("Unit","kg"),"storage_location":st.text_input("Storage location","Approved temporary storage"),"handler":st.text_input("Responsible handler","Authorized owner")}
        if st.button("Create waste manifest draft",key="p14_waste"):
            try: st.session_state["p14_waste_result"]=waste_manifest_record(waste)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p14_waste_result"):
            st.json(st.session_state["p14_waste_result"])
            st.download_button("Download waste draft JSON",json.dumps(st.session_state["p14_waste_result"],ensure_ascii=False,indent=2),"environmental_waste_draft.json","application/json")
    with tabs[5]:
        observation=st.text_area("Observation / near miss","Describe release, leak, exceedance or ecological concern.")
        c1,c2=st.columns(2)
        severity=c1.selectbox("Severity (site risk matrix 1–5)",[1,2,3,4,5],index=2,key="p14_severity")
        likelihood=c2.selectbox("Likelihood (site risk matrix 1–5)",[1,2,3,4,5],index=2,key="p14_likelihood")
        verified=st.checkbox("Existing controls independently verified",key="p14_controls")
        if st.button("Screen incident priority",key="p14_incident"):
            try: st.session_state["p14_incident_result"]=environmental_incident_screen(observation,severity,likelihood,verified)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p14_incident_result"): st.json(st.session_state["p14_incident_result"])
    with tabs[6]:
        finding=st.text_area("Audit finding","Describe evidence-based finding.")
        c1,c2=st.columns(2)
        reference=c1.text_input("Requirement / permit reference","Enter current clause / permit")
        owner=c2.text_input("Action owner","Environmental engineer")
        due=st.text_input("Due date","YYYY-MM-DD")
        if st.button("Create environmental audit action",key="p14_audit"):
            try: st.session_state["p14_audit_result"]=create_environmental_audit_action(finding,reference,owner,due)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p14_audit_result"):
            st.json(st.session_state["p14_audit_result"])
            st.download_button("Download audit action JSON",json.dumps(st.session_state["p14_audit_result"],ensure_ascii=False,indent=2),"environmental_audit_action.json","application/json")
    st.markdown("#### Phase 14 governance / நிர்வாகக் கட்டுப்பாடுகள்")
    st.markdown("- Permit limits, reference conditions, averaging periods, stack flow and calibration requirements must come from applicable consent/permit and approved methods; examples are not regulatory limits.\n- GHG factors must identify source, vintage, geography, unit, GWP basis and organizational boundary. Keep Scope 1/2/3 inventories distinct.\n- Effluent screening requires representative sampling, chain of custody, preservation, accredited laboratory methods and unit consistency.\n- Waste classification, storage compatibility, labeling, transporter and disposal must follow current local requirements and authorized personnel.\n- Incident risk scores are illustrative only; follow site emergency, notification and escalation procedures immediately when applicable.\n- Maintain ISO 14001-style aspects/impacts, legal register, objectives, operational controls, audit evidence and corrective-action effectiveness. This tool does not claim certification.\n- No automatic environmental permit filing, regulator notification, process control action or waste transfer is executed.")


elif page == "Enterprise ESG & Governance Intelligence":
    st.subheader("Enterprise ESG & Governance Intelligence / நிறுவன ESG நிர்வாக நுண்ணறிவு")
    st.info("Offline decision-support workspace. Regulatory obligations, ESG calculations, materiality and audit records are drafts until validated by accountable owners. No automatic legal interpretation or external filing.")
    tabs=st.tabs(["ESG KPI", "GHG Inventory", "Materiality", "Regulatory Register", "Evidence Integrity", "Audit Findings", "Sustainability Projects", "Management Review"])
    with tabs[0]:
        st.markdown("#### ESG performance KPI / செயல்திறன் குறியீடு")
        c1,c2=st.columns(2)
        kname=c1.text_input("KPI name","Energy intensity")
        unit=c2.text_input("KPI unit","MWh / tonne")
        c1,c2=st.columns(2)
        num=c1.number_input("Numerator",min_value=0.0,value=1200.0,key="p15_kpin")
        den=c2.number_input("Denominator",min_value=0.0,value=100.0,key="p15_kpid")
        period=st.text_input("Reporting period","FY2026")
        boundary=st.text_input("Organizational / operational boundary","Plant A – defined operational control")
        direction=st.selectbox("Performance direction",["lower_is_better","higher_is_better","informational"])
        if st.button("Calculate ESG KPI",key="p15_kpi"):
            try: st.session_state["p15_kpi_result"]=calculate_esg_kpi(kname,num,den,unit,period,boundary,direction)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p15_kpi_result"): st.json(st.session_state["p15_kpi_result"])
    with tabs[1]:
        st.markdown("#### Scope 1 / 2 / 3 activity inventory")
        scope=st.selectbox("GHG scope",["Scope 1","Scope 2","Scope 3"])
        c1,c2=st.columns(2)
        activity=c1.number_input("Activity quantity",min_value=0.0,value=1000.0,key="p15_activity")
        factor=c2.number_input("Emission factor (kg CO₂e / unit)",min_value=0.0,value=.4,key="p15_factor")
        unit=st.text_input("Activity unit","kWh",key="p15_scope_unit")
        factor_source=st.text_input("Factor source / vintage","Enter approved source and year",key="p15_factor_source")
        inv_period=st.text_input("Inventory period","FY2026",key="p15_scope_period")
        inv_boundary=st.text_input("Inventory boundary","Defined organizational boundary",key="p15_scope_boundary")
        if st.button("Calculate scope inventory",key="p15_scope_calc"):
            try: st.session_state["p15_scope_result"]=calculate_scope_inventory(scope,activity,factor,unit,factor_source,inv_period,inv_boundary)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p15_scope_result"): st.json(st.session_state["p15_scope_result"])
    with tabs[2]:
        st.markdown("#### Double-materiality workshop screening")
        c1,c2,c3=st.columns(3)
        impact=c1.selectbox("Impact materiality (1–5)",[1,2,3,4,5],index=2)
        financial=c2.selectbox("Financial materiality (1–5)",[1,2,3,4,5],index=2)
        stakeholder=c3.selectbox("Stakeholder input (optional)",["Not entered",1,2,3,4,5])
        rationale=st.text_area("Rationale and stakeholder evidence")
        if st.button("Create materiality screening",key="p15_materiality"):
            try: st.session_state["p15_materiality_result"]=assess_materiality(impact,financial,None if stakeholder=="Not entered" else stakeholder,rationale)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p15_materiality_result"): st.json(st.session_state["p15_materiality_result"])
    with tabs[3]:
        st.markdown("#### Regulatory obligation register draft")
        c1,c2=st.columns(2)
        ref=c1.text_input("Law / permit / clause reference","Enter authoritative reference")
        jurisdiction=c2.text_input("Jurisdiction","India – confirm applicable state / central scope")
        topic=st.text_input("Topic","Air emissions / water / waste / energy")
        obligation=st.text_area("Obligation summary","Enter reviewed obligation and applicability conditions.")
        c1,c2=st.columns(2)
        owner=c1.text_input("Accountable owner","Compliance manager")
        due=c2.text_input("Next due date","YYYY-MM-DD")
        applicability=st.selectbox("Applicability",["REVIEW_REQUIRED","APPLICABLE","NOT_APPLICABLE"])
        source=st.text_input("Official source URL / document reference","")
        if st.button("Create regulatory register draft",key="p15_reg"):
            try: st.session_state["p15_reg_result"]=create_regulatory_obligation(ref,jurisdiction,topic,obligation,owner,due,applicability,source)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p15_reg_result"):
            st.json(st.session_state["p15_reg_result"])
            st.download_button("Download obligation JSON",json.dumps(st.session_state["p15_reg_result"],ensure_ascii=False,indent=2),"regulatory_obligation_draft.json","application/json")
    with tabs[4]:
        st.markdown("#### Evidence integrity register")
        uploaded=st.file_uploader("Upload evidence file to calculate SHA-256",key="p15_evidence")
        c1,c2=st.columns(2)
        etype=c1.text_input("Evidence type","Energy meter report")
        source_system=c2.text_input("Source system","Historian / SAP / laboratory")
        c1,c2=st.columns(2)
        eperiod=c1.text_input("Evidence period","FY2026-Q1")
        eowner=c2.text_input("Evidence owner","Data steward")
        confidentiality=st.selectbox("Classification",["PUBLIC","INTERNAL","CONFIDENTIAL","RESTRICTED"])
        requirement=st.text_input("Related ESG / audit requirement","")
        if st.button("Create evidence hash record",key="p15_hash"):
            try:
                if uploaded is None: raise ValueError("Upload an evidence file first")
                st.session_state["p15_evidence_result"]=create_evidence_record(uploaded.getvalue(),uploaded.name,etype,source_system,eperiod,eowner,confidentiality,requirement)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p15_evidence_result"):
            st.json(st.session_state["p15_evidence_result"])
            st.download_button("Download evidence metadata JSON",json.dumps(st.session_state["p15_evidence_result"],ensure_ascii=False,indent=2),"evidence_hash_record.json","application/json")
    with tabs[5]:
        st.markdown("#### ESG audit finding and corrective action")
        finding=st.text_area("Finding","Describe the observed nonconformity / improvement opportunity.")
        criterion=st.text_input("Audit criterion / control","Applicable policy, permit or standard clause")
        evidence_ids=st.text_input("Evidence IDs (comma separated)","ESG-EVIDENCE-001")
        c1,c2=st.columns(2)
        owner=c1.text_input("Finding owner","Control owner")
        due=c2.text_input("Due date","YYYY-MM-DD")
        severity=st.selectbox("Severity",["Low","Medium","High","Critical"])
        if st.button("Create audit finding draft",key="p15_finding"):
            try: st.session_state["p15_finding_result"]=create_audit_finding(finding,criterion,[x.strip() for x in evidence_ids.split(",") if x.strip()],owner,due,severity)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p15_finding_result"):
            st.json(st.session_state["p15_finding_result"])
            st.download_button("Download audit finding JSON",json.dumps(st.session_state["p15_finding_result"],ensure_ascii=False,indent=2),"esg_audit_finding.json","application/json")
    with tabs[6]:
        st.markdown("#### Sustainability initiative tracking")
        name=st.text_input("Initiative","Boiler efficiency improvement")
        c1,c2,c3=st.columns(3)
        baseline=c1.number_input("Baseline",min_value=0.0,value=100.0,key="p15_base")
        target=c2.number_input("Target",min_value=0.0,value=80.0,key="p15_target")
        current=c3.number_input("Current",min_value=0.0,value=92.0,key="p15_current")
        unit=st.text_input("Metric unit","MWh / tonne",key="p15_project_unit")
        c1,c2=st.columns(2)
        bp=c1.text_input("Baseline period","FY2025")
        tp=c2.text_input("Target period","FY2027")
        c1,c2,c3=st.columns(3)
        cost=c1.number_input("Investment cost",min_value=0.0,value=100000.0,key="p15_cost")
        savings=c2.number_input("Annual financial savings",min_value=0.0,value=25000.0,key="p15_savings")
        avoided=c3.number_input("Annual avoided tCO₂e estimate",min_value=0.0,value=20.0,key="p15_avoided")
        if st.button("Track sustainability initiative",key="p15_initiative"):
            try: st.session_state["p15_initiative_result"]=track_sustainability_initiative(name,baseline,target,current,unit,bp,tp,cost,savings,avoided)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p15_initiative_result"): st.json(st.session_state["p15_initiative_result"])
    with tabs[7]:
        st.markdown("#### ESG management review minutes")
        c1,c2=st.columns(2)
        review_period=c1.text_input("Review period","FY2026-Q1",key="p15_review_period")
        chair=c2.text_input("Chair","Plant head",key="p15_chair")
        attendees=st.text_input("Attendees (comma separated)","Operations, HSE, Finance, HR, Compliance")
        decisions=st.text_area("Management decisions","")
        risks=st.text_area("Risks, opportunities and resource needs","")
        actions=st.text_area("Actions (one per line)","")
        if st.button("Create management review draft",key="p15_review"):
            try: st.session_state["p15_review_result"]=create_management_review_record(review_period,chair,[x.strip() for x in attendees.split(",") if x.strip()],decisions,risks,[x.strip() for x in actions.splitlines() if x.strip()])
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p15_review_result"):
            st.json(st.session_state["p15_review_result"])
            st.download_button("Download management review JSON",json.dumps(st.session_state["p15_review_result"],ensure_ascii=False,indent=2),"esg_management_review.json","application/json")
    st.markdown("#### Phase 15 governance / நிர்வாகக் கட்டுப்பாடுகள்")
    st.markdown("- Define reporting entity, consolidation approach, operational/financial control boundary, period, exclusions and restatement policy before calculating KPIs.\n- Keep Scope 1, Scope 2 and Scope 3 activity records distinct; document emission factor source, geography, vintage, unit and GWP basis.\n- Materiality scores are workshop prompts only; stakeholder engagement, impact pathways, financial horizons and approved methodology are required.\n- Regulatory register entries must be checked against authoritative, current jurisdiction-specific sources and legal counsel/compliance owners.\n- SHA-256 supports file-integrity checks but does not establish authenticity, approval, completeness or compliant retention.\n- Audit findings require independent evidence review, root cause, corrective action and effectiveness verification before closure.\n- Sustainability savings and avoided emissions require approved baselines, measurement boundaries and verification.\n- Management review records remain drafts until formally approved; no automatic regulator filing, assurance statement or certification is produced.")

elif page == "Enterprise Digital Operations Command Center":
    st.subheader("Enterprise Digital Operations Command Center / நிறுவன டிஜிட்டல் செயல்பாட்டு மையம்")
    st.info("Cross-plant reporting and governed workflow proposals. Site inputs are manually entered demonstration data unless connected through an approved read-only integration. No control-system commands are executed.")
    tabs=st.tabs(["Executive Command Center","Cross-Plant Benchmark","Strategic Scenarios","Workflow Orchestration","Action Prioritization"])
    with tabs[0]:
        st.markdown("#### Enterprise portfolio snapshot / பல ஆலை ஒருங்கிணைந்த நிலை")
        raw=st.text_area("Plant snapshots JSON",json.dumps([
            {"site_id":"PLANT-A","site_name":"Thermal Plant A","period":"FY2026-Q1","production":1000,"energy_mwh":4200,"water_m3":8500,"emissions_tco2e":720,"availability_pct":94.5,"safety_events":1,"open_critical_actions":2},
            {"site_id":"PLANT-B","site_name":"Manufacturing Plant B","period":"FY2026-Q1","production":800,"energy_mwh":2800,"water_m3":5100,"emissions_tco2e":310,"availability_pct":97.2,"safety_events":0,"open_critical_actions":1}
        ],ensure_ascii=False,indent=2),height=260,key="p16_sites")
        risks=st.text_area("Top enterprise risks (one per line)","Critical equipment reliability\nPermit renewal deadline")
        decisions=st.text_area("Executive decisions required (one per line)","Approve reliability improvement budget\nResolve overdue compliance actions")
        if st.button("Consolidate enterprise command view",key="p16_rollup"):
            try:
                parsed=json.loads(raw)
                roll=enterprise_rollup(parsed)
                st.session_state["p16_rollup_result"]=roll
                st.session_state["p16_brief"]=executive_brief(roll,[x for x in risks.splitlines() if x.strip()],[x for x in decisions.splitlines() if x.strip()])
            except (ValueError,TypeError,json.JSONDecodeError) as exc: st.error(f"Invalid site data: {exc}")
        if st.session_state.get("p16_rollup"):
            r=st.session_state["p16_rollup"]
            c1,c2,c3,c4=st.columns(4)
            c1.metric("Sites",r["site_count"])
            c2.metric("Production",f'{r["production"]:,.2f}')
            c3.metric("Avg. availability",f'{r["average_availability_pct"]:.2f}%')
            c4.metric("Open critical actions",f'{r["totals"]["open_critical_actions"]:,.0f}')
            st.json(st.session_state["p16_brief"])
            st.download_button("Download executive brief JSON",json.dumps(st.session_state["p16_brief"],ensure_ascii=False,indent=2),"enterprise_executive_brief.json","application/json")
            st.dataframe(r["sites"],use_container_width=True)
    with tabs[1]:
        st.markdown("#### Comparable site performance ranking")
        metric=st.selectbox("Benchmark metric",["energy_intensity_mwh_per_unit","water_intensity_m3_per_unit","emissions_intensity_tco2e_per_unit","availability_pct"])
        direction=st.selectbox("Direction",["Lower is better","Higher is better"])
        if st.button("Rank sites using current snapshot",key="p16_benchmark"):
            try:
                data=json.loads(st.session_state.get("p16_sites",raw))
                st.session_state["p16_benchmark_result"]=benchmark_sites(data,metric,direction=="Lower is better")
            except (ValueError,TypeError,json.JSONDecodeError) as exc: st.error(str(exc))
        if st.session_state.get("p16_benchmark_result"): st.json(st.session_state["p16_benchmark_result"])
    with tabs[2]:
        st.markdown("#### Strategic scenario comparison / மூலோபாயத் திட்ட மதிப்பீடு")
        name=st.text_input("Scenario name","Waste heat recovery programme")
        c1,c2=st.columns(2)
        benefit=c1.number_input("Expected benefit (currency-neutral estimate)",min_value=0.0,value=500000.0,key="p16_benefit")
        cost=c2.number_input("Implementation cost",min_value=0.0,value=300000.0,key="p16_cost")
        c1,c2,c3=st.columns(3)
        risk=c1.selectbox("Risk score (1–5)",[1,2,3,4,5],index=2)
        alignment=c2.selectbox("Strategic alignment (1–5)",[1,2,3,4,5],index=3)
        confidence=c3.slider("Evidence confidence (%)",0,100,60)
        months=st.number_input("Time to value (months)",min_value=1,value=12,key="p16_months")
        if st.button("Score strategic scenario",key="p16_scenario"):
            try: st.session_state["p16_scenario_result"]=score_strategic_scenario(name,benefit,cost,risk,alignment,confidence,months)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p16_scenario_result"): st.json(st.session_state["p16_scenario_result"])
    with tabs[3]:
        st.markdown("#### Governed workflow orchestration / மனித அங்கீகார workflow")
        st.caption("Role labels in this local demo are workflow authorization inputs, not authenticated identity. Production deployment needs enterprise identity, signed approvals and access control.")
        with st.form("p16_workflow_form"):
            c1,c2=st.columns(2)
            title=c1.text_input("Workflow title")
            site=c2.text_input("Site ID","PLANT-A")
            description=st.text_area("Description / expected outcome")
            c1,c2=st.columns(2)
            owner=c1.text_input("Accountable owner")
            due=c2.text_input("Due date (YYYY-MM-DD)")
            priority=st.selectbox("Priority",["Low","Medium","High","Critical"])
            source=st.text_input("Source case / audit / risk reference","")
            submitted=st.form_submit_button("Create workflow draft")
        if submitted:
            try:
                draft=create_enterprise_action(title,description,site,owner,due,priority,source)
                st.session_state["p16_new_workflow"]=save_workflow(OPS_DB_PATH,draft)
                st.success("Workflow draft saved locally.")
            except (ValueError,KeyError) as exc: st.error(str(exc))
        workflows=list_workflows(OPS_DB_PATH)
        if workflows:
            st.markdown("**Existing workflows**")
            st.dataframe([{"workflow_id":w["workflow_id"],"title":w["title"],"site_id":w["site_id"],"owner":w["owner"],"status":w["status"],"priority":w["priority"]} for w in workflows],use_container_width=True)
            selected=st.selectbox("Select workflow", [w["workflow_id"] for w in workflows],key="p16_selected_wf")
            current=next(w for w in workflows if w["workflow_id"]==selected)
            st.write("Current status:",current["status"])
            allowed=sorted({x for x in {"Submitted","Approved","Rejected","In Progress","Completed","Blocked","Closed","Cancelled","Reopened"} if x in __import__("industrial_ai.enterprise_ops",fromlist=["WORKFLOW_TRANSITIONS"]).WORKFLOW_TRANSITIONS.get(current["status"],set())})
            if allowed:
                c1,c2=st.columns(2)
                target=c1.selectbox("Requested transition",allowed,key="p16_transition")
                role=c2.selectbox("Actor role",["Initiator","Approver","Owner","Governance Admin"],key="p16_role")
                actor=st.text_input("Actor identifier","local-demo-user",key="p16_actor")
                reason=st.text_input("Reason (required for reject/block/cancel/reopen)","",key="p16_reason")
                if st.button("Apply authorized workflow transition",key="p16_apply"):
                    try:
                        proposal=transition_workflow(current["status"],target,role,actor,reason)
                        updated=update_workflow_status(OPS_DB_PATH,selected,proposal)
                        st.success(f"Workflow updated: {updated['status']}")
                    except (ValueError,PermissionError,KeyError) as exc: st.error(str(exc))
            st.markdown("**Immutable-style transition event history (local append-only event rows)**")
            st.json(list_workflow_events(OPS_DB_PATH,selected))
        else: st.caption("No workflow drafts saved yet.")
    with tabs[4]:
        st.markdown("#### Action urgency and SLA screening")
        c1,c2,c3=st.columns(3)
        priority=c1.selectbox("Priority",["Low","Medium","High","Critical"],key="p16_action_priority")
        due=c2.date_input("Due date",key="p16_action_due")
        status=c3.selectbox("Action status",["Open","In Progress","Completed","Closed","Cancelled"],key="p16_action_status")
        if st.button("Prioritize action",key="p16_action_screen"):
            try: st.session_state["p16_action_result"]=prioritize_action(priority,due.isoformat(),status)
            except ValueError as exc: st.error(str(exc))
        if st.session_state.get("p16_action_result"): st.json(st.session_state["p16_action_result"])
    st.markdown("#### Phase 16 governance / நிர்வாகக் கட்டுப்பாடுகள்")
    st.markdown("- Consolidate only comparable reporting periods, operational boundaries, units and production definitions; reconcile source data before executive use.\n- Cross-plant ranking is not a league table unless process mix, capacity, weather, product quality and data quality are normalized.\n- Scenario scores are transparent heuristics, not NPV/IRR, investment advice or delegated approval.\n- Workflow roles in this demo are not authentication. Production requires SSO, least privilege, separation of duties, secure audit retention and approved records management.\n- Workflow transitions are guarded by role and state; high-impact work still requires PTW/LOTO, risk assessment and authorized site procedures.\n- All integrations should be read-only at OT boundary. No PLC/DCS/SIS/ESD commands, setpoint changes, interlock bypass, purchase order, permit filing or external transaction is executed.")

elif page == "Enterprise Knowledge Graph & Decision Lineage":
    st.subheader("Enterprise Knowledge Graph & Decision Lineage / நிறுவன அறிவு வரைபடம் மற்றும் முடிவு தடமறிதல்")
    st.info("Local, evidence-linked knowledge graph. Entities and relationships begin as proposals and require owner validation. It does not automatically infer facts or replace engineering approval.")
    tabs=st.tabs(["Graph Overview","Entity Registry","Relationship Builder","Graph Explorer","Evidence Provenance","Decision Lineage","Organizational Memory"])
    with tabs[0]:
        summary=graph_summary(KNOWLEDGE_GRAPH_DB_PATH)
        c1,c2,c3,c4=st.columns(4)
        c1.metric("Entities",sum(summary["entity_counts"].values()))
        c2.metric("Relationships",sum(summary["relationship_counts"].values()))
        c3.metric("Evidence",summary["evidence_records"])
        c4.metric("Decisions",summary["decision_records"])
        st.markdown("**Entity type counts**")
        st.json(summary["entity_counts"])
        st.markdown("**Relationship type counts**")
        st.json(summary["relationship_counts"])
        st.caption(f"Lineage events recorded: {summary['lineage_events']}")
    with tabs[1]:
        st.markdown("#### Create entity proposal / அறிவு உருப்படி பதிவு")
        c1,c2=st.columns(2)
        etype=c1.selectbox("Entity type",sorted(ENTITY_TYPES))
        name=c2.text_input("Entity name")
        c1,c2=st.columns(2)
        site=c1.text_input("Site ID (optional)","PLANT-A")
        domain=c2.selectbox("Domain",["Operations","Process","Mechanical","Electrical","Instrumentation","Maintenance","Reliability","HSE","Quality","Supply Chain","Environment","Finance","Governance","IT/OT"])
        description=st.text_area("Description / Tamil-English context")
        source=st.text_input("Source document / system reference")
        c1,c2=st.columns(2)
        valid_from=c1.text_input("Valid from (optional)","")
        valid_to=c2.text_input("Valid to (optional)","")
        if st.button("Save entity proposal",key="p17_add_entity"):
            try:
                item=create_entity(etype,name,site,domain,description,source,{},valid_from,valid_to)
                add_entity(KNOWLEDGE_GRAPH_DB_PATH,item)
                st.success(f"Entity proposal saved: {item['entity_id']}")
            except (ValueError,KeyError) as exc: st.error(str(exc))
        st.markdown("**Search entity registry**")
        q=st.text_input("Search by name / description",key="p17_search")
        type_filter=st.selectbox("Filter entity type",["All"]+sorted(ENTITY_TYPES),key="p17_type_filter")
        results=search_entities(KNOWLEDGE_GRAPH_DB_PATH,q,None if type_filter=="All" else type_filter)
        st.dataframe([{"entity_id":e["entity_id"],"type":e["entity_type"],"name":e["name"],"site":e["site_id"],"domain":e["domain"],"status":e["status"]} for e in results],use_container_width=True)
    with tabs[2]:
        st.markdown("#### Link two registered entities")
        entities=search_entities(KNOWLEDGE_GRAPH_DB_PATH)
        if len(entities)>=2:
            labels={f"{e['entity_id']} | {e['name']}":e["entity_id"] for e in entities}
            c1,c2=st.columns(2)
            src_label=c1.selectbox("Source entity",list(labels),key="p17_src")
            dst_options=[x for x in labels if labels[x]!=labels[src_label]]
            dst_label=c2.selectbox("Target entity",dst_options,key="p17_dst")
            rel_type=st.selectbox("Relationship",sorted(RELATION_TYPES))
            ref=st.text_input("Relationship evidence reference")
            confidence=st.slider("Confidence (evidence quality, not AI certainty)",0.0,1.0,1.0,.05)
            if st.button("Save relationship proposal",key="p17_add_rel"):
                try:
                    rel=create_relationship(labels[src_label],labels[dst_label],rel_type,ref,confidence)
                    add_relationship(KNOWLEDGE_GRAPH_DB_PATH,rel)
                    st.success(f"Relationship proposal saved: {rel['relationship_id']}")
                except (ValueError,KeyError) as exc: st.error(str(exc))
        else: st.caption("Create at least two entities before linking them.")
    with tabs[3]:
        st.markdown("#### Explore graph neighborhood")
        entities=search_entities(KNOWLEDGE_GRAPH_DB_PATH)
        if entities:
            choices={f"{e['entity_id']} | {e['name']}":e["entity_id"] for e in entities}
            selected=st.selectbox("Root entity",list(choices),key="p17_root")
            c1,c2=st.columns(2)
            depth=c1.slider("Traversal depth",1,5,2)
            direction=c2.selectbox("Direction",["both","outgoing","incoming"])
            if st.button("Explore connected knowledge",key="p17_explore"):
                try: st.session_state["p17_graph_result"]=graph_neighbors(KNOWLEDGE_GRAPH_DB_PATH,choices[selected],depth,direction)
                except (ValueError,KeyError) as exc: st.error(str(exc))
            if st.session_state.get("p17_graph_result"):
                gr=st.session_state["p17_graph_result"]
                st.write(f"Connected nodes: {len(gr['nodes'])} | Relationships: {len(gr['relationships'])}")
                st.dataframe([{"id":n["entity_id"],"type":n["entity_type"],"name":n["name"],"site":n["site_id"]} for n in gr["nodes"]],use_container_width=True)
                st.dataframe([{"source":e["source_id"],"relation":e["relation_type"],"target":e["target_id"],"confidence":e["confidence"]} for e in gr["relationships"]],use_container_width=True)
                st.download_button("Download graph neighborhood JSON",json.dumps(gr,ensure_ascii=False,indent=2),"knowledge_graph_neighborhood.json","application/json")
        else: st.caption("No entities registered.")
    with tabs[4]:
        st.markdown("#### Evidence provenance / ஆதார ஆவண தடமறிதல்")
        upload=st.file_uploader("Upload evidence file for SHA-256 hash",key="p17_evidence_upload")
        c1,c2=st.columns(2)
        filename=c1.text_input("Evidence filename override","",key="p17_filename")
        source_system=c2.text_input("Source system","Document Control / Historian",key="p17_source_system")
        c1,c2=st.columns(2)
        owner=c1.text_input("Evidence owner","Document controller",key="p17_evidence_owner")
        period=c2.text_input("Evidence period","FY2026-Q1",key="p17_evidence_period")
        classification=st.selectbox("Confidentiality",["PUBLIC","INTERNAL","CONFIDENTIAL","RESTRICTED"],key="p17_classification")
        reference=st.text_input("Related entity / requirement reference",key="p17_evidence_ref")
        if st.button("Create provenance record",key="p17_add_evidence"):
            try:
                if upload is None: raise ValueError("Upload an evidence file first")
                ev=create_evidence_provenance(upload.getvalue(),filename or upload.name,source_system,owner,period,classification,reference)
                add_evidence(KNOWLEDGE_GRAPH_DB_PATH,ev)
                st.session_state["p17_last_evidence"]=ev
                st.success(f"Evidence hash stored: {ev['evidence_id']}")
            except (ValueError,KeyError) as exc: st.error(str(exc))
        if st.session_state.get("p17_last_evidence"): st.json(st.session_state["p17_last_evidence"])
    with tabs[5]:
        st.markdown("#### Decision record and evidence lineage")
        title=st.text_input("Decision title","Pump overhaul versus replacement")
        decision=st.text_area("Decision / தீர்மானம்","")
        rationale=st.text_area("Evidence-based rationale","")
        c1,c2=st.columns(2)
        owner=c1.text_input("Decision owner","Asset manager")
        period=c2.text_input("Decision period","FY2026-Q1")
        evidence_ids=st.text_input("Evidence IDs (comma separated)","")
        alternatives=st.text_input("Alternatives considered (comma separated)","")
        risks=st.text_area("Residual risks / assumptions","")
        if st.button("Save decision draft",key="p17_decision"):
            try:
                d=create_decision_record(title,decision,rationale,owner,period,[x.strip() for x in evidence_ids.split(",") if x.strip()],[x.strip() for x in alternatives.split(",") if x.strip()],risks)
                add_decision(KNOWLEDGE_GRAPH_DB_PATH,d)
                st.session_state["p17_last_decision"]=d
                st.success(f"Decision draft saved: {d['decision_id']}")
            except (ValueError,KeyError) as exc: st.error(str(exc))
        decisions=list_decisions(KNOWLEDGE_GRAPH_DB_PATH)
        if decisions:
            st.dataframe([{"decision_id":d["decision_id"],"title":d["title"],"owner":d["owner"],"period":d["period"],"status":d["status"]} for d in decisions],use_container_width=True)
            dmap={f"{d['decision_id']} | {d['title']}":d["decision_id"] for d in decisions}
            selected_decision=st.selectbox("Decision lineage record",list(dmap),key="p17_decision_select")
            st.json(lineage_for_subject(KNOWLEDGE_GRAPH_DB_PATH,dmap[selected_decision]))
    with tabs[6]:
        st.markdown("#### Organizational memory / நிறுவன அறிவு நினைவகம்")
        st.markdown("Curated and evidence-referenced knowledge is stored as entities, relationships, documents and decision records. No automatic model training or unreviewed memory mutation occurs.")
        q=st.text_input("Find institutional knowledge",key="p17_memory_query")
        mem=search_entities(KNOWLEDGE_GRAPH_DB_PATH,q)
        for e in mem[:50]:
            with st.expander(f"{e['entity_type']} · {e['name']} · {e['entity_id']}"):
                st.write(e["description"])
                st.write("Domain:",e["domain"],"| Site:",e["site_id"])
                st.write("Source:",e["source_reference"] or "Not supplied")
                st.write("Validity:",e["valid_from"],"to",e["valid_to"])
                st.json(lineage_for_subject(KNOWLEDGE_GRAPH_DB_PATH,e["entity_id"]))
    st.markdown("#### Phase 17 governance / நிர்வாகக் கட்டுப்பாடுகள்")
    st.markdown("- All entities and relationships are proposals; validate identifiers, engineering context, dates and source evidence before operational use.\n- Temporal validity fields preserve the asserted valid-time window. Superseded or changed facts should be recorded as new versions with explicit evidence, not silently overwritten.\n- Confidence is a user-entered evidence-quality indicator, not an AI probability or truth score.\n- SHA-256 is an integrity checksum only; maintain source authenticity, access controls, retention, backups and approvals separately.\n- Decision records capture rationale, alternatives, evidence IDs and residual risks; they do not grant authority to execute work.\n- The graph is a local SQLite knowledge layer, not a distributed enterprise graph database or automated causal inference engine.\n- Protect confidential operational information. Use approved data classification and least-privilege access.\n- No PLC/DCS/SIS/ESD control, automatic work execution, unreviewed regulatory interpretation or model self-training is performed.")
elif page == "Autonomous Research Intelligence":
    st.subheader("Autonomous Research Intelligence & Evidence-Based Innovation / தன்னாட்சி ஆராய்ச்சி நுண்ணறிவு")
    st.info("Offline research workspace. It organizes locally supplied literature and evidence; it does not autonomously browse the internet, certify standards compliance, or replace controlled OEM/site documents.")
    summary = research_summary(RESEARCH_DB_PATH)
    c1,c2=st.columns(2)
    c1.metric("Registered sources / ஆதாரங்கள்", summary["sources"])
    c2.metric("Research artifacts / ஆய்வு பதிவுகள்", sum(summary["artifacts"].values()))
    tabs=st.tabs(["Source Library","Literature Synthesis","Knowledge Gaps","Innovation Opportunities","Experiment Planning","Research Register"])
    with tabs[0]:
        st.markdown("#### Register an OEM / standards / research source")
        title=st.text_input("Source title / ஆவணத் தலைப்பு",key="p18_src_title")
        source_type=st.selectbox("Source type",sorted(SOURCE_TYPES),key="p18_src_type")
        c1,c2=st.columns(2)
        authors=c1.text_input("Author / organization",key="p18_authors")
        publisher=c2.text_input("Publisher",key="p18_publisher")
        c1,c2=st.columns(2)
        year=c1.number_input("Publication year (0 = unknown)",min_value=0,max_value=2200,value=0,key="p18_year")
        revision=c2.text_input("Revision / edition",key="p18_revision")
        reference=st.text_input("Document ID / local reference / URL",key="p18_ref")
        evidence=st.selectbox("Evidence classification",sorted(EVIDENCE_LEVELS),key="p18_evidence")
        scope=st.text_input("Plant / asset / domain applicability",key="p18_scope")
        keywords=st.text_input("Keywords (comma-separated)",key="p18_keywords")
        abstract=st.text_area("Abstract / extracted technical summary",key="p18_abstract")
        notes=st.text_area("Applicability notes, limitations and review notes",key="p18_notes")
        source_file=st.file_uploader("Optional source file (hash only; original remains with user)",key="p18_file")
        if st.button("Register research source",key="p18_add_source"):
            try:
                item=create_source_record(title,source_type,authors=authors,publisher=publisher,
                    publication_year=int(year) if year else None,reference_uri=reference,abstract=abstract,
                    keywords=keywords,evidence_level=evidence,site_asset_scope=scope,revision=revision,
                    file_bytes=source_file.getvalue() if source_file else None,notes=notes)
                add_source(RESEARCH_DB_PATH,item)
                st.success(f"Source registered: {item['source_id']}")
            except (ValueError,KeyError) as exc: st.error(str(exc))
        st.markdown("#### Search local source library")
        query=st.text_input("Search title, abstract, keyword or applicability",key="p18_search")
        source_rows=list_sources(RESEARCH_DB_PATH,query)
        st.dataframe([{"ID":x["source_id"],"Title":x["title"],"Type":x["source_type"],
            "Year":x["publication_year"],"Evidence":x["evidence_level"],"Scope":x["site_asset_scope"],
            "SHA-256":x["sha256"]} for x in source_rows],use_container_width=True,hide_index=True)
    with tabs[1]:
        st.markdown("#### Evidence-linked literature synthesis / ஆதார அடிப்படையிலான ஆய்வுச் சுருக்கம்")
        t=st.text_input("Synthesis title",key="p18_syn_title")
        q=st.text_area("Research question",key="p18_syn_q")
        findings=st.text_area("Key findings (distinguish source facts from interpretation)",key="p18_syn_find")
        contradictions=st.text_area("Conflicting findings / disagreements",key="p18_syn_conflict")
        limitations=st.text_area("Limitations, uncertainty and applicability",key="p18_syn_limit")
        ids=st.text_input("Linked source IDs (comma-separated)",key="p18_syn_ids")
        owner=st.text_input("Research owner", "Engineering Research Team",key="p18_syn_owner")
        if st.button("Save synthesis draft",key="p18_syn_save"):
            try:
                a=create_literature_synthesis(t,q,findings,[x.strip() for x in ids.split(",") if x.strip()],contradictions,limitations,owner)
                save_artifact(RESEARCH_DB_PATH,a); st.success(f"Draft saved: {a['artifact_id']}")
            except ValueError as exc: st.error(str(exc))
    with tabs[2]:
        st.markdown("#### Cross-domain technical knowledge gap register")
        t=st.text_input("Gap title",key="p18_gap_title")
        domain=st.selectbox("Engineering domain",["Process","Mechanical","Electrical","Instrumentation & Control","Reliability","Materials & Corrosion","HSE / Process Safety","Energy","Environment","OT Cybersecurity","Quality","Supply Chain","Multi-domain"],key="p18_gap_domain")
        statement=st.text_area("What is unknown, conflicting or unsupported?",key="p18_gap_statement")
        impact=st.text_area("Potential engineering / business impact",key="p18_gap_impact")
        ids=st.text_input("Evidence source IDs",key="p18_gap_ids")
        owner=st.text_input("Gap owner","Engineering Research Team",key="p18_gap_owner")
        if st.button("Save knowledge gap",key="p18_gap_save"):
            try:
                a=create_knowledge_gap(t,domain,statement,impact,[x.strip() for x in ids.split(",") if x.strip()],owner)
                save_artifact(RESEARCH_DB_PATH,a); st.success(f"Gap saved: {a['artifact_id']}")
            except ValueError as exc: st.error(str(exc))
    with tabs[3]:
        st.markdown("#### Innovation opportunity pipeline")
        t=st.text_input("Opportunity title",key="p18_opp_title")
        problem=st.text_area("Problem / unmet need",key="p18_opp_problem")
        approach=st.text_area("Proposed technical approach",key="p18_opp_approach")
        value=st.text_area("Expected value and measurable benefit",key="p18_opp_value")
        risks=st.text_area("Technical, operational, cyber, safety and deployment risks",key="p18_opp_risks")
        ids=st.text_input("Evidence source IDs",key="p18_opp_ids")
        owner=st.text_input("Opportunity owner","Innovation Lead",key="p18_opp_owner")
        if st.button("Save innovation opportunity",key="p18_opp_save"):
            try:
                a=create_innovation_opportunity(t,problem,approach,value,risks,[x.strip() for x in ids.split(",") if x.strip()],owner)
                save_artifact(RESEARCH_DB_PATH,a); st.success(f"Opportunity saved: {a['artifact_id']}")
            except ValueError as exc: st.error(str(exc))
    with tabs[4]:
        st.markdown("#### Reproducible experiment plan / மீண்டும் செயல்படுத்தக்கூடிய பரிசோதனைத் திட்டம்")
        t=st.text_input("Experiment title",key="p18_exp_title")
        hypothesis=st.text_area("Testable hypothesis",key="p18_exp_hyp")
        method=st.text_area("Method, sample selection, baseline and reproducibility steps",key="p18_exp_method")
        metrics=st.text_area("Success metrics and measurement method",key="p18_exp_metrics")
        controls=st.text_area("Controls, risk assessment, approvals and safety safeguards",key="p18_exp_controls")
        stop=st.text_area("Stop criteria and rollback / abort conditions",key="p18_exp_stop")
        ids=st.text_input("Evidence source IDs",key="p18_exp_ids")
        owner=st.text_input("Experiment owner","Research Engineer",key="p18_exp_owner")
        if st.button("Save experiment plan draft",key="p18_exp_save"):
            try:
                a=create_experiment_plan(t,hypothesis,method,metrics,controls,stop,[x.strip() for x in ids.split(",") if x.strip()],owner)
                save_artifact(RESEARCH_DB_PATH,a); st.success(f"Experiment plan saved: {a['artifact_id']}")
            except ValueError as exc: st.error(str(exc))
    with tabs[5]:
        st.markdown("#### Consolidated research register")
        kind=st.selectbox("Artifact type",["All","SYNTHESIS","KNOWLEDGE_GAP","INNOVATION_OPPORTUNITY","EXPERIMENT_PLAN"],key="p18_kind")
        rows=list_artifacts(RESEARCH_DB_PATH,None if kind=="All" else kind)
        for item in rows:
            with st.expander(f"{item['artifact_type']} · {item['title']} · {item['artifact_id']}"):
                st.write("Owner:",item["owner"],"| Status:",item["status"])
                st.json(item["body"])
                st.write("Linked sources:",", ".join(item["linked_source_ids"]) or "None")
                if item["linked_source_ids"]:
                    linked=[x for x in list_sources(RESEARCH_DB_PATH) if x["source_id"] in item["linked_source_ids"]]
                    st.dataframe([{"ID":x["source_id"],"Title":x["title"],"Type":x["source_type"],"Revision":x["revision"],"Reference":x["reference_uri"]} for x in linked],use_container_width=True)
    st.markdown("#### Phase 18 governance / நிர்வாகக் கட்டுப்பாடுகள்")
    st.markdown("""
    - Use controlled, licensed and current copies of OEM manuals, standards and site procedures. Register edition, revision, applicability and document-control reference.
    - A source hash is an integrity fingerprint, not proof of authorship, authenticity, approval or correctness.
    - Synthesis records are human-authored research drafts. Cite source IDs and verify each claim in the original publication; record contradictory evidence and uncertainty.
    - Do not copy restricted standards or proprietary OEM material into unapproved systems. Follow copyright, licensing, confidentiality and retention rules.
    - Knowledge gaps and innovation ideas are hypotheses, not validated findings. Experiments require MOC, HAZID/risk review, PTW/LOTO where applicable, management approval and competent supervision.
    - No autonomous internet research, model training, equipment control, PLC/DCS/SIS/ESD write, setpoint change or operational execution is performed.
    - This local SQLite register is a research governance prototype, not a validated systematic-review platform or certification engine.
    """)

elif page == "Engineering Validation & Pilot Lifecycle":
    st.subheader("Engineering Validation, Technology Transfer & Pilot Readiness / பொறியியல் சரிபார்ப்பு மற்றும் பைலட் தயார்நிலை")
    st.info("Governance and evidence tracking only. A status in this application is not engineering certification, MOC approval, permit authorization or permission to operate.")
    summary=validation_summary(VALIDATION_DB_PATH)
    c1,c2,c3=st.columns(3)
    c1.metric("Validation records",summary["validation_records"])
    c2.metric("Transfer packages",summary["transfer_packages"])
    c3.metric("Pilot projects",summary["pilots"])
    tabs=st.tabs(["Engineering Validation","Technology Transfer","Pilot Readiness","Innovation Lifecycle","Register & Audit"])
    with tabs[0]:
        st.markdown("#### Verification / validation record")
        title=st.text_input("Validation title",key="p19_val_title")
        vtype=st.selectbox("Validation type",sorted(VALIDATION_TYPES),key="p19_val_type")
        scope=st.text_area("Scope, configuration and version under test",key="p19_val_scope")
        criteria=st.text_area("Acceptance criteria (measurable and approved)",key="p19_val_criteria")
        method=st.text_area("Test method, environment, dataset and reproducibility",key="p19_val_method")
        result=st.text_area("Observed result and deviations",key="p19_val_result")
        refs=st.text_input("Evidence references (comma-separated)",key="p19_val_refs")
        reviewer=st.text_input("Responsible reviewer",key="p19_val_reviewer")
        issues=st.text_area("Open issues / limitations",key="p19_val_issues")
        if st.button("Create validation record",key="p19_val_save"):
            try:
                rec=create_validation_record(title,vtype,scope,criteria,method,result,[x.strip() for x in refs.split(",") if x.strip()],reviewer,issues)
                add_validation_record(VALIDATION_DB_PATH,rec); st.success(f"Validation record created: {rec['record_id']}")
            except ValueError as exc: st.error(str(exc))
        st.caption("A reviewer may record DRAFT, IN_REVIEW, ACCEPTED, REJECTED or CONDITIONAL. Acceptance is a recorded review outcome, not a safety or regulatory certification.")
    with tabs[1]:
        st.markdown("#### Technology transfer / technology handover package")
        title=st.text_input("Package title",key="p19_ttp_title")
        technology=st.text_input("Technology / solution and version",key="p19_ttp_technology")
        receiving=st.text_input("Receiving department / accountable owner",key="p19_ttp_owner")
        sections={}
        prompts={
        "TECHNICAL_PACKAGE":"Architecture, design basis, configuration, dependencies and limitations",
        "OPERATIONS_HANDOVER":"Operating concept, approved procedures and escalation",
        "MAINTENANCE_HANDOVER":"Maintenance strategy, diagnostics and support boundaries",
        "TRAINING":"Training audience, materials and competency evidence",
        "DOCUMENTATION":"Controlled drawings, manuals, revisions and records",
        "SUPPORT_PLAN":"Support model, ownership, SLA proposal and escalation",
        "SPARES_AND_TOOLS":"Required tools, spares, licenses and lifecycle needs",
        "CYBERSECURITY":"Threat model, hardening, access, backup and recovery"}
        for key in TRANSFER_SECTIONS:
            sections[key]=st.text_area(f"{key} — {prompts[key]}",key=f"p19_ttp_{key}")
        refs=st.text_input("Source validation / evidence record IDs",key="p19_ttp_refs")
        gaps=st.text_area("Transfer gaps, assumptions and outstanding actions",key="p19_ttp_gaps")
        if st.button("Save technology transfer package",key="p19_ttp_save"):
            try:
                pkg=create_transfer_package(title,technology,receiving,sections,[x.strip() for x in refs.split(",") if x.strip()],gaps)
                save_transfer_package(VALIDATION_DB_PATH,pkg); st.success(f"Transfer package saved: {pkg['package_id']}")
            except ValueError as exc: st.error(str(exc))
    with tabs[2]:
        st.markdown("#### Pilot project and readiness gate register")
        title=st.text_input("Pilot title",key="p19_pilot_title")
        c1,c2=st.columns(2)
        site=c1.text_input("Plant / site",key="p19_pilot_site")
        owner=c2.text_input("Accountable pilot owner",key="p19_pilot_owner")
        metrics=st.text_area("Success metrics, baseline and target",key="p19_pilot_metrics")
        stop=st.text_area("Stop criteria, abort triggers and rollback conditions",key="p19_pilot_stop")
        risk=st.text_area("Risk summary and known constraints",key="p19_pilot_risk")
        if st.button("Create pilot readiness record",key="p19_pilot_create"):
            try:
                pilot=create_pilot(title,site,owner,metrics,stop,risk)
                save_pilot(VALIDATION_DB_PATH,pilot); st.success(f"Pilot created: {pilot['pilot_id']}")
            except ValueError as exc: st.error(str(exc))
        pilots=list_pilots(VALIDATION_DB_PATH)
        if pilots:
            selected=st.selectbox("Select pilot",pilots,format_func=lambda p:f"{p['pilot_id']} · {p['title']} · {p['current_stage']}",key="p19_pilot_select")
            st.write(f"Stage: **{selected['current_stage']}** · Site: {selected['site']} · Owner: {selected['owner']}")
            for gate in PILOT_GATES:
                g=selected["gates"][gate]
                with st.expander(f"{'✓' if g['complete'] else '○'} {gate}"):
                    done=st.checkbox("Gate reviewed and complete",value=g["complete"],key=f"p19_gate_done_{gate}_{selected['pilot_id']}")
                    ev=st.text_input("Evidence reference",value=g["evidence"],key=f"p19_gate_ev_{gate}_{selected['pilot_id']}")
                    rev=st.text_input("Reviewer",value=g["reviewer"],key=f"p19_gate_rev_{gate}_{selected['pilot_id']}")
                    if st.button("Save gate review",key=f"p19_gate_save_{gate}_{selected['pilot_id']}"):
                        try:
                            update_pilot_gate(VALIDATION_DB_PATH,selected["pilot_id"],gate,done,ev,rev)
                            st.success("Gate review saved. Refresh selection to view updated status.")
                        except (ValueError,KeyError) as exc: st.error(str(exc))
            complete=sum(1 for x in selected["gates"].values() if x["complete"])
            st.progress(complete/len(PILOT_GATES),text=f"Readiness evidence recorded: {complete}/{len(PILOT_GATES)}")
            st.warning("Pilot execution is blocked in the lifecycle until every configured readiness gate is completed with evidence and reviewer. Completion does not itself authorize field work.")
    with tabs[3]:
        st.markdown("#### Controlled innovation lifecycle transitions")
        pilots=list_pilots(VALIDATION_DB_PATH)
        if pilots:
            chosen=st.selectbox("Pilot / innovation record",pilots,format_func=lambda p:f"{p['pilot_id']} · {p['title']} ({p['current_stage']})",key="p19_lifecycle_select")
            next_stage=st.selectbox("Target lifecycle stage",sorted(LIFECYCLE_STAGES),key="p19_target_stage")
            rationale=st.text_area("Transition rationale and decision basis",key="p19_transition_reason")
            approver=st.text_input("Accountable approver / reviewer",key="p19_transition_approver")
            refs=st.text_input("Evidence references",key="p19_transition_refs")
            if st.button("Record lifecycle transition",key="p19_transition_save"):
                try:
                    result=transition_pilot(VALIDATION_DB_PATH,chosen["pilot_id"],next_stage,rationale,approver,[x.strip() for x in refs.split(",") if x.strip()])
                    st.success(f"Lifecycle recorded: {result['from']} → {result['to']}")
                except (ValueError,KeyError) as exc: st.error(str(exc))
            history=lifecycle_history(VALIDATION_DB_PATH,chosen["pilot_id"])
            st.dataframe(history,use_container_width=True,hide_index=True)
        else: st.caption("Create a pilot record first.")
    with tabs[4]:
        st.markdown("#### Validation and transfer audit registers")
        vals=list_validation_records(VALIDATION_DB_PATH)
        for rec in vals:
            with st.expander(f"{rec['record_id']} · {rec['title']} · {rec['status']}"):
                st.json(rec)
                new_status=st.selectbox("Review outcome",sorted(REVIEW_STATUSES),key=f"p19_review_{rec['record_id']}")
                note=st.text_input("Reviewer note / outstanding issue",key=f"p19_review_note_{rec['record_id']}")
                if st.button("Update review status",key=f"p19_review_save_{rec['record_id']}"):
                    try:
                        update_validation_status(VALIDATION_DB_PATH,rec["record_id"],new_status,note)
                        st.success("Review status updated.")
                    except (ValueError,KeyError) as exc: st.error(str(exc))
        st.markdown("#### Technology transfer packages")
        for pkg in list_transfer_packages(VALIDATION_DB_PATH):
            with st.expander(f"{pkg['package_id']} · {pkg['title']}"):
                st.write("Technology:",pkg["technology"],"| Receiving owner:",pkg["receiving_owner"])
                st.json(pkg["sections"])
                st.write("Source references:",pkg["source_refs"])
                st.write("Gaps:",pkg["gaps"] or "None recorded")
    st.markdown("#### Phase 19 governance / நிர்வாகக் கட்டுப்பாடுகள்")
    st.markdown("""
    - Acceptance criteria must be defined before testing and linked to a controlled configuration, version, environment and reproducible evidence.
    - Review outcomes record a human decision; they do not certify compliance, performance, functional safety or production readiness.
    - Technology transfer requires receiving-owner acceptance, training/competency evidence, support ownership, controlled documentation and cybersecurity review.
    - Pilot readiness gates are conservative workflow checks. Site management of change, HAZID/HAZOP as applicable, PTW/LOTO, environmental permits, cyber authorization and emergency planning remain governed by site systems.
    - Pilot execution is not permitted by this application alone. A completed checklist is not a permit, MOC approval or operational authorization.
    - No PLC/DCS/SIS/ESD write-back, control action, autonomous equipment operation or field trial execution is implemented.
    """)

elif page == "Release 1.0 Governance Center":
    st.subheader("Release 1.0 Governance Center / இறுதி வெளியீட்டு நிர்வாகம்")
    st.caption("Phases 20–24 are integrated release-governance workstreams. Records remain evidence-backed and human-reviewed; this page does not deploy software or authorize plant operations.")
    summary = release_summary(RELEASE_DB_PATH)
    c1,c2,c3 = st.columns(3)
    c1.metric("Release governance records", summary["artifact_total"])
    c2.metric("Evidence-backed accepted", summary["accepted"])
    c3.metric("Open / blocked", summary["open_or_blocked"])
    tabs = st.tabs(["Phase 20 · Deployment", "Phase 21 · Integration", "Phase 22 · SRE & DR", "Phase 23 · Acceptance", "Phase 24 · Final Release", "Release Gate & Export"])
    phase_tab_map = {20:tabs[0],21:tabs[1],22:tabs[2],23:tabs[3],24:tabs[4]}
    phase_help = {
        20:"Environment inventory, rollout sequencing, deployment verification and rollback planning.",
        21:"Cross-domain integration checks, data reconciliation and full regression evidence.",
        22:"Security reviews, SLI/SLO targets, incidents, postmortems, performance and backup/restore/DR exercises.",
        23:"User acceptance, operational handover, training, support and accountable owner review.",
        24:"Documentation completeness, ZIP/package verification, known limitations and Release 1.0 sign-off.",
    }
    for phase, tab in phase_tab_map.items():
        with tab:
            st.markdown(f"**{RELEASE_PHASES[phase]}**")
            st.write(phase_help[phase])
            with st.form(f"release_create_{phase}"):
                artifact_type = st.selectbox("Artifact type", sorted(RELEASE_ARTIFACT_TYPES[phase]), key=f"release_type_{phase}")
                title = st.text_input("Record title", key=f"release_title_{phase}")
                owner = st.text_input("Accountable owner", key=f"release_owner_{phase}")
                details = st.text_area("Details / criteria / results / risks / rollback or recovery notes", key=f"release_details_{phase}")
                evidence = st.text_input("Evidence references (comma-separated)", key=f"release_evidence_{phase}")
                submitted = st.form_submit_button("Create governance record")
            if submitted:
                try:
                    rec=create_release_artifact(phase,artifact_type,title,owner,{"details":details},[x.strip() for x in evidence.split(",") if x.strip()])
                    save_release_artifact(RELEASE_DB_PATH,rec)
                    st.success(f"Record created: {rec['artifact_id']}")
                    st.rerun()
                except ValueError as exc: st.error(str(exc))
            records=list_release_artifacts(RELEASE_DB_PATH,phase)
            st.markdown("#### Register")
            if records:
                st.dataframe([{"ID":r["artifact_id"],"Type":r["artifact_type"],"Title":r["title"],"Owner":r["owner"],"Status":r["status"],"Evidence refs":len(r["evidence_refs"])} for r in records],use_container_width=True,hide_index=True)
                selected=st.selectbox("Review record",records,format_func=lambda r:f"{r['artifact_id']} · {r['title']} ({r['status']})",key=f"release_review_select_{phase}")
                with st.expander("Selected record details"):
                    st.json({k:selected[k] for k in ("artifact_id","phase","artifact_type","title","owner","status","payload","evidence_refs","reviewer","review_note","created_at","updated_at")})
                with st.form(f"release_review_{phase}"):
                    new_status=st.selectbox("Review status",["IN_REVIEW","BLOCKED","ACCEPTED","REJECTED","CLOSED"],key=f"release_status_{phase}")
                    reviewer=st.text_input("Reviewer / actor",key=f"release_reviewer_{phase}")
                    rationale=st.text_area("Review rationale",key=f"release_rationale_{phase}")
                    more_evidence=st.text_input("Additional evidence references (comma-separated)",key=f"release_more_evidence_{phase}")
                    review_submit=st.form_submit_button("Record review transition")
                if review_submit:
                    try:
                        transition_release_artifact(RELEASE_DB_PATH,selected["artifact_id"],new_status,reviewer,rationale,[x.strip() for x in more_evidence.split(",") if x.strip()])
                        st.success("Review transition recorded in the audit history.")
                        st.rerun()
                    except (ValueError,KeyError) as exc: st.error(str(exc))
            else: st.info("No records yet. Create a record with an accountable owner and evidence references.")
    with tabs[5]:
        st.markdown("#### Release completion gates")
        st.warning("A phase with no records is NOT ASSESSED, not complete. Acceptance requires reviewer, rationale and evidence reference. This register is not an independent certification.")
        st.dataframe(release_gate_report(RELEASE_DB_PATH),use_container_width=True,hide_index=True)
        bundle=export_release_bundle(RELEASE_DB_PATH)
        st.download_button("Export release governance evidence (JSON)",json.dumps(bundle,ensure_ascii=False,indent=2),"release_1_0_governance_evidence.json","application/json")
        st.markdown("#### Release 1.0 completion checklist")
        st.markdown("""
        - [ ] Phases 1–19 regression suite passes and existing records are preserved.
        - [ ] Phase 20 deployment environment, rollback and verification evidence reviewed.
        - [ ] Phase 21 integration, data reconciliation and regression evidence reviewed.
        - [ ] Phase 22 security, SLO, performance, backup/restore and DR evidence reviewed.
        - [ ] Phase 23 user acceptance, support, training and operational ownership accepted.
        - [ ] Phase 24 documentation, package integrity, known limitations and release sign-off accepted.
        - [ ] Site-specific engineering, OT cybersecurity, safety and management approvals completed outside this application.
        """)

elif page == "Engineering Limits":
    st.subheader("Engineering Limits / பொறியியல் வரம்புகள்")
    st.warning("Demo configuration என்பது மென்பொருள் சோதனைக்கான synthetic data. உண்மையான plant-ல் OEM datasheet, approved operating envelope, protection study மற்றும் authorized engineering approval இல்லாமல் limits அமைக்க வேண்டாம்.")
    st.json(config)
    st.download_button("Download current YAML", CONFIG_PATH.read_text(encoding="utf-8"), "equipment_limits.yaml", "text/yaml")

elif page == "System Information":
    st.subheader("System Information")
    st.markdown("""
    - Application: Streamlit
    - Business logic: Python native modules
    - Local database: SQLite
    - Configuration: YAML
    - Visualization: Plotly
    - External paid API: Not used
    - Backend frameworks: FastAPI and Flask are not used
    - Initial industrial integration mode: read-only
    """)
    st.code("streamlit run app.py", language="bash")

st.divider()
st.caption("Safety boundary: This application is advisory monitoring software. It does not control PLC/DCS/SIS/ESD, issue trip commands, bypass interlocks, or replace approved operating procedures.")
