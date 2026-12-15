"""Testes para os endpoints de personagens."""
import pytest

from app.core.config import settings
from app.core.rate_limit import limiter
from app.schemas.character import Region, Vision, WeaponType


def test_root(client):
    """Testa o endpoint raiz."""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    

def test_list_all(client):
    """Testa o endpoint de listagem de personagens."""
    response = client.get("/api/v1/characters")
    assert response.status_code == 200
    assert len(response.json()["characters"]) == 5
    

def test_filter_by_region(client):
    response = client.get("/api/v1/characters", params={"region": "Inazuma"})
    ids = {c["id"] for c in response.json()["characters"]}
    assert ids == {"ayaka", "thoma"}
    

def test_filter_ignores_case(client):
    response = client.get("/api/v1/characters", params={"region": "inazuma"})
    assert len(response.json()["characters"]) == 2
    

def test_combined_filters(client):
    response = client.get("/api/v1/characters", params={"region": "Inazuma", "vision": "cryo"})
    assert [c["id"] for c in response.json()["characters"]] == ["ayaka"]
    

def test_filter_by_rarity(client):
    response = client.get("/api/v1/characters", params={"rarity": 5})
    assert len(response.json()["characters"]) == 3
    

def test_without_results(client):
    response = client.get("/api/v1/characters", params={"region": "Natlan"})
    assert response.status_code == 200
    assert response.json()["characters"] == []
    

def test_pagination(client):
    response = client.get("/api/v1/characters", params={"limit": 2, "offset": 4})
    assert len(response.json()["characters"]) == 1 # Pula 4 e sobra 1
    

def test_get_by_id(client):
    response = client.get("/api/v1/characters/diluc")
    assert response.status_code == 200
    assert response.json()["name"] == "Diluc"
    

def test_get_by_id_not_found(client):
    response = client.get("/api/v1/characters/abc")
    assert response.status_code == 404
    assert "abc" in response.json()["detail"]
    

def test_invalid_rarity(client):
    response = client.get("/api/v1/characters", params={"rarity": 6})
    assert response.status_code == 422
    

def test_invalid_region_returns_422(client):
    response = client.get("/api/v1/characters", params={"region": "Atlantis"})
    assert response.status_code == 422
    

def test_by_combat_role_partial(client):
    response = client.get("/api/v1/characters", params={"combat_role": "healer"})
    assert [c["id"] for c in response.json()["characters"]] == ["barbara"]
    

def test_filter_by_affiliation_ignores_accents(client):
    # "cla" sem acento deve encontrar "Clã Kamisato"
    response = client.get("/api/v1/characters", params={"affiliation": "cla"})
    assert {c["id"] for c in response.json()["characters"]} == {"ayaka", "thoma"}
    

def test_search_by_name(client):
    response = client.get("/api/v1/characters", params={"q": "HU TAO"})
    assert [c["id"] for c in response.json()["characters"]] == ["hu-tao"]
    

def test_combined_text_and_enum_filters(client):
    response = client.get("/api/v1/characters", params={"combat_role": "main dps", "region": "Inazuma"})
    assert [c["id"] for c in response.json()["characters"]] == ["ayaka"]
    

def test_filters_route_returns_available_values(client):
    response = client.get("/api/v1/characters/filters")
    assert response.status_code == 200
    
    body = response.json()
    # Enums seguem a ordem declarada no schema, e só entram valores presentes
    assert body["regions"] == [r.value for r in Region if r.value in {"Mondstadt", "Liyue", "Inazuma"}]
    assert body["visions"] == [v.value for v in Vision if v.value in {"Cryo", "Hydro", "Pyro"}]
    assert body["weapon_types"] == [wt.value for wt in WeaponType if wt.value in {"Sword", "Claymore", "Polearm", "Catalyst"}]
    assert body["rarities"] == [4, 5]
    

def test_filters_route_returns_combat_roles_split(client):
    response = client.get("/api/v1/characters/filters")
    roles = response.json()["combat_roles"]

    # "Healer/Support" deve virar duas funções separadas
    assert roles == ["Healer", "Main DPS", "Support"]
    assert "Healer/Support" not in roles   
    
    
def test_list_returns_pagination_info(client):
    body = client.get("/api/v1/characters", params={"limit": 2, "offset": 1}).json()
    assert body["total"] == 5
    assert body["limit"] == 2
    assert body["offset"] == 1
    assert len(body["characters"]) == 2
    

def test_total_counts_all_filtered_results_not_just_the_page(client):
    body = client.get(
        "/api/v1/characters", params={"region": "Inazuma", "limit": 1}
    ).json()
    assert body["total"] == 2 # os dois de Inazuma, mesmo com limit=1
    assert len(body["characters"]) == 1
    

def test_offset_beyond_total_returns_empty_items(client):
    body = client.get("/api/v1/characters", params={"offset": 100}).json()
    assert body["total"] == 5
    assert body["characters"] == []
    

def test_stats_route_not_shadowed_by_id(client):
    response = client.get("/api/v1/characters/stats")
    assert response.status_code == 200
    

def test_status_groups_sum_to_total(client):
    """Em cada grupo a soma dos grupos deve ser igual ao total."""
    body = client.get("/api/v1/characters/stats").json()
    for group in ("by_region", "by_vision", "by_weapon_type", "by_rarity"):
        assert sum(item["count"] for item in body[group]) == body["total"]
        

def test_stats_follow_enum_order(client):
    """Os rótulos seguem a ordem dos Enums e incluem categorias vazias."""
    body = client.get("/api/v1/characters/stats").json()
    assert [i["label"] for i in body["by_region"]] == [r.value for r in Region]
    assert [i["label"] for i in body["by_vision"]] == [r.value for r in Vision]
    assert [i["label"] for i in body["by_weapon_type"]] == [r.value for r in WeaponType]
    assert [i["label"] for i in body["by_rarity"]] == ["4", "5"]
    
    
@pytest.mark.parametrize("param", ["q", "combat_role", "affiliation"])
def test_text_param_above_limit_returns_422(client, param):
    too_long = "a" * (settings.max_text_length + 1)
    response = client.get("api/v1/characters", params={param: too_long})
    assert response.status_code == 422
    

@pytest.mark.parametrize("param", ["q", "combat_role", "affiliation"])
def test_text_at_limit_is_accepted(client, param):
    text = "a" * settings.max_text_length
    response = client.get("/api/v1/characters", params={param: text})
    assert response.status_code == 200
    assert response.json()["total"] == 0
    

def test_rate_limit_returns_429_after_limit(client):
    """Passando do limite configurado a API devolve 429."""
    allowed = int(settings.rate_limit.split("/")[0])

    limiter.enabled = True # ligado só nesse teste
    try:
        statuses = [
            client.get("/api/v1/characters").status_code
            for _ in range(allowed + 1)
        ]
    finally:
        limiter.enabled = False # garante o desligamento mesmo se o teste falhar

    assert statuses[:allowed] == [200] * allowed # as primeiras passam
    assert statuses[-1] == 429                   # a seguinte é bloqueada


def test_id_muito_longo_retorna_422(client):
    id_longo = "a" * (settings.max_text_length + 1)
    response = client.get(f"/api/v1/characters/{id_longo}")
    assert response.status_code == 422


def test_id_no_limite_retorna_404(client):
    id_no_limite = "a" * settings.max_text_length
    response = client.get(f"/api/v1/characters/{id_no_limite}")
    assert response.status_code == 404 # tamanho aceito, só não existe