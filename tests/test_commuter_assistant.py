"""Automated tests for src/commuter_assistant.py."""

from src.commuter_assistant import CommuterAssistantLLM


def test_siddapura_query_without_keyerror():
    assistant = CommuterAssistantLLM()
    reply = assistant.answer_query("When is the next bus to Siddapura?")

    assert "Siddapura" in reply
    assert "44 Daily Buses" in reply


def test_bengaluru_volvo_sleeper_queries_without_keyerror():
    assistant = CommuterAssistantLLM()

    volvo_reply = assistant.answer_query("Show me Bengaluru sleeper and Volvo timings")
    night_reply = assistant.answer_query("night bus to bangalore")

    for reply in (volvo_reply, night_reply):
        assert "Bengaluru" in reply
        assert "Intercity Express" in reply


def test_gokarna_to_kumta_schedule_query():
    assistant = CommuterAssistantLLM()
    reply = assistant.answer_query("When is the next bus from Gokarna to Kumta?")

    assert "Gokarna" in reply
    assert "Kumta" in reply
    assert "08386-256233" in reply


def test_delay_context_severe_vs_normal():
    assistant = CommuterAssistantLLM()

    severe_reply = assistant.answer_query(
        "Are there severe delays right now?",
        context={
            "predicted_delay": 25.0,
            "route": "Gokarna - Kumta Main Line",
            "stop": "Gokarna Main Bus Stand",
        },
    )
    normal_reply = assistant.answer_query(
        "Are there delays right now?",
        context={
            "predicted_delay": 5.0,
            "route": "Gokarna - Kumta Main Line",
            "stop": "Gokarna Main Bus Stand",
        },
    )

    assert "Severe Delay Alert" in severe_reply
    assert "25.0 minutes" in severe_reply
    assert "Konkan Railway" in severe_reply

    assert "Within normal operating tolerance" in normal_reply
    assert "5.0 minutes" in normal_reply


def test_graph_explanation_and_default_fallback_queries():
    assistant = CommuterAssistantLLM()

    graph_reply = assistant.answer_query(
        "Explain Euclidean distance vs road network graph tortuosity in OSMnx"
    )
    assert "Tortuosity Ratio" in graph_reply
    assert "34%" in graph_reply

    fallback_reply = assistant.answer_query("Hello, what can you help me with?")
    assert "Transit Intelligence Assistant" in fallback_reply


def test_proactive_alerts_threshold_behavior():
    assistant = CommuterAssistantLLM()

    assert (
        assistant.check_proactive_alerts(
            20.0, "R_GOK_KUM", "Gokarna Main Stand", "08:15"
        )
        is None
    )

    alert = assistant.check_proactive_alerts(
        25.4, "R_GOK_KUM", "Gokarna Main Stand", "08:15"
    )
    assert alert is not None
    assert alert["alert_type"] == "SEVERE_DELAY_PROACTIVE_ALERT"
    assert alert["predicted_delay_min"] == 25.4
    assert alert["estimated_arrival"] == "08:40"
    assert len(alert["suggested_alternatives"]) >= 1

    # Unknown route_id should still return a fallback suggested alternative
    fallback_alert = assistant.check_proactive_alerts(
        30.0, "R_UNKNOWN_999", "Unknown Stand", "09:00"
    )
    assert fallback_alert is not None
    assert len(fallback_alert["suggested_alternatives"]) == 1


def test_kumta_to_bhatkal_live_route_and_delay_typo_query():
    assistant = CommuterAssistantLLM()
    reply = assistant.answer_query(
        "when is the next bus from kumta to bhatkal and how much dilay it is"
    )

    assert "Kumta" in reply
    assert "Bhatkal" in reply
    assert "Next Bus:" in reply
    assert "Predicted Delay" in reply
    assert "Destination ETA:" in reply
    assert "Konkan Railway" in reply
