import pytest

from it_helpdesk import tickets
from it_helpdesk.agent import build, chat


@pytest.fixture
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(tickets, "DB", tmp_path / "tickets.db")


def test_build(dummy_key):
    assert build() is not None


def test_ticket_lifecycle(temp_db):
    t = tickets.create_ticket("VPN drops", "Disconnects every 10 min", "network", "high", "alice")
    assert t["status"] == "open" and t["priority"] == "high"
    t = tickets.update_ticket(t["id"], status="waiting_on_user", note="Disable power saving on NIC")
    assert t["status"] == "waiting_on_user" and t["notes"][0]["note"].startswith("Disable")
    assert tickets.search_tickets("VPN", requester="alice")[0]["id"] == t["id"]
    assert "error" in tickets.update_ticket(t["id"], status="bogus")
    assert "error" in tickets.get_ticket(9999)


@pytest.mark.llm
async def test_multi_turn_session(temp_db):
    _first, second = await chat(["My VPN keeps disconnecting every 10 minutes on Windows. Please open a ticket.",
                                "I tried that and it still drops. Please escalate the ticket to high priority."])
    assert tickets.search_tickets("VPN")
    assert second.strip()
