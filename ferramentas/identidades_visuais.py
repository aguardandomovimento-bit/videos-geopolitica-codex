# -*- coding: utf-8 -*-
"""12 identidades visuais unicas por conta (zero pegada digital compartilhada)."""

IDENTIDADES = {
    "ronaldo": {"nome": "Verde Ouro Brasil", "bg": (10, 26, 18), "ac": (255, 210, 40), "borda": (30, 175, 85), "sub": (255, 255, 255), "sub_hl": (255, 220, 40), "seta": (255, 65, 65)},
    "cassio": {"nome": "Azul Jornalismo", "bg": (12, 22, 42), "ac": (70, 185, 255), "borda": (45, 130, 230), "sub": (255, 255, 255), "sub_hl": (95, 205, 255), "seta": (255, 195, 35)},
    "george": {"nome": "Laranja Urgente", "bg": (28, 16, 10), "ac": (255, 135, 35), "borda": (235, 95, 25), "sub": (255, 250, 235), "sub_hl": (255, 165, 45), "seta": (255, 70, 115)},
    "francisco": {"nome": "Vermelho Alerta", "bg": (30, 10, 14), "ac": (255, 65, 65), "borda": (215, 35, 45), "sub": (255, 255, 255), "sub_hl": (255, 215, 60), "seta": (255, 220, 40)},
    "flavio": {"nome": "Grafite Militar", "bg": (18, 22, 26), "ac": (175, 220, 75), "borda": (110, 155, 55), "sub": (245, 250, 240), "sub_hl": (190, 245, 85), "seta": (255, 90, 50)},
    "gustavo": {"nome": "Roxo Analise", "bg": (22, 12, 34), "ac": (195, 120, 255), "borda": (155, 75, 235), "sub": (255, 255, 255), "sub_hl": (255, 210, 65), "seta": (65, 225, 195)},
    "joao_marcelo": {"nome": "Ciano Radar", "bg": (8, 26, 34), "ac": (50, 230, 220), "borda": (25, 175, 185), "sub": (245, 255, 255), "sub_hl": (255, 215, 55), "seta": (255, 85, 85)},
    "snia": {"nome": "Vinho Dourado", "bg": (34, 12, 22), "ac": (255, 195, 75), "borda": (185, 55, 95), "sub": (255, 248, 240), "sub_hl": (255, 205, 85), "seta": (255, 215, 60)},
    "daniel": {"nome": "Petroleo Neon", "bg": (10, 20, 28), "ac": (125, 255, 110), "borda": (50, 195, 130), "sub": (255, 255, 255), "sub_hl": (135, 255, 115), "seta": (255, 105, 45)},
    "fagner": {"nome": "Onyx Branco", "bg": (16, 16, 20), "ac": (255, 215, 50), "borda": (225, 225, 235), "sub": (255, 255, 255), "sub_hl": (255, 215, 50), "seta": (255, 60, 60)},
    "poder": {"nome": "Aco Imperial", "bg": (14, 18, 30), "ac": (255, 175, 45), "borda": (75, 125, 215), "sub": (255, 255, 255), "sub_hl": (255, 185, 55), "seta": (255, 75, 75)},
    "patriota": {"nome": "Patriota Forte", "bg": (10, 24, 14), "ac": (255, 225, 35), "borda": (35, 165, 70), "sub": (255, 255, 255), "sub_hl": (255, 230, 50), "seta": (255, 75, 55)},
}


def get_identidade(chave=None):
    if not chave:
        return IDENTIDADES["ronaldo"]
    return IDENTIDADES.get(str(chave).strip().lower(), IDENTIDADES["ronaldo"])
