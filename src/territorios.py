"""Território de cada escola, conforme a "Divisão por Território 2026" (SSGEIR).

Os nomes são os usados na planilha. Escolas fora da lista (hoje, as creches
comunitárias "C.C.") aparecem como "Sem território"."""

from __future__ import annotations

import re
import unicodedata

SEM_TERRITORIO = "Sem território"

ESCOLAS_POR_TERRITORIO = {
    "Leste": [
        "E.M. Heloneida Studart",
        "E.M. Prof. Bolíva de Lima Gaêtho",
    ],
    "Norte 1": [
        "E.M. Antinéia Silveira Miranda",
        "E.M. Dr. Antônio Coutinho de Azevedo",
        "E.M. José de Anchieta",
        "E.M. Rachide da Glória Salim Saker",
        "UMEI Hermógenes Reis",
        "UMEI Marly Sarney",
        "UMEI Vice-Prefeito Luiz Eduardo Travassos do Carmo",
        "UMEI Zilda Arns",
    ],
    "Norte 2": [
        "E.M. Adelino Magalhães",
        "E.M. Altivo César",
        "E.M. Governador Roberto Silveira",
        "E.M. João Brazil",
        "E.M. Maestro Heitor Villa-Lobos",
        "E.M. Mestra Fininha",
        "E.M. Profᵃ. Maria Felisberta Baptisa da Trindade",
        "E.M. Prof. André Trouche",
        "E.M. Tiradentes",
        "UMEI Jacy Pacheco",
        "UMEI Neuza Brizola",
        "UMEI Professor írio Molinari",
        "UMEI Prof. Iguatemi Coquinot de Alcântara Nunes",
        "UMEI Rosalina de Araújo Costa",
        "UMEI Barreto - Therezinha Calil",
    ],
    "Norte 3": [
        "E.M. Demenciano Antônio de Moura",
        "E.M. Djalma Coutinho de Oliveira",
        "E.M. Dom José Pereira Alves",
        "E.M. Ernani Moreira Franco",
        "E.M. Jacinta Medela",
        "E.M. Noronha Santos",
        "E.M. Paulo Freire",
        "E.M. Profᵃ. Maria de Lourdes Barbosa Santos",
        "E.M. Sebastiana Gonçalves Pinho",
        "E.M. Vila Costa Monteiro",
        "NAEI Sebastião Luiz Tatagiba",
        "NAEI Vila Ipiranga",
        "UMEI Alberto Brandão",
        "UMEI Julieta Botelho",
        "UMEI São Januário - Edison Rodrigues",
        "UMEI Jorge Nassim Vieira Najjar",
        "UMEI Prof. Nilo Neves",
        "UMEI Profᵃ. Maria José Mansur Barbosa",
        "UMEI Profᵃ. Marilza da Conceição Rocha Medina",
        "UMEI Profᵃ. Regina Leite Garcia",
        "UMEI Renata Gonçalves Magaldi",
    ],
    "Pendotiba": [
        "E.M. Diógenes Ribeiro de Mendonça",
        "E.M. Felisberto de Carvalho",
        "E.M. Honorina de Carvalho",
        "E.M. Levi Carneiro",
        "E.M. Prof. Horácio Pacheco",
        "E.M. Sítio do Ipê",
        "E.M. Vera Lúcia Machado",
        "UMEI Almir Garcia da Silva",
        "UMEI Elenir Ramos Meireles",
        "UMEI Gabriela Mistral",
        "UMEI Governador Eduardo Campos",
        "UMEI Profᵃ. Lisaura Machado Ruas",
        "UMEI Vinícius de Moraes",
    ],
    "Praias da Baía 1": [
        "E.M. Anísio Teixeira",
        "E.M. Ayrton Senna",
        "E.M. Dr. Alberto Francisco Torres",
        "E.M. Nossa Senhora da Penha",
        "E.M. Santos Dumont",
        "UMEI Alberto de Oliveira",
        "UMEI Antônio Vieira da Rocha",
        "UMEI Leni dos Santos Oliveira",
        "UMEI Maria Vitória Ayres Neves",
        "UMEI Portugal Pequeno",
        "UMEI  Profᵃ. Denise Mendes Cardia",
        "UMEI Hilka de Araújo Peçanha",
        "UMEI Rosalda Paim",
    ],
    "Praias da Baía 2": [
        "E.M. Helena Antipoff",
        "E.M. Julia Cortines",
        "E.M. Padre Leonel Franca",
        "E.M. Profᵃ. Elvira Lúcia Esteves de Vaconcelos",
        "E.M. Profᵃ. Lucia Maria da Silveira Rocha",
        "E.M. Profᵃ. Maria Ângela Moreira Pinto",
        "E.M. Prof. Paulo de Almeida Campos",
        "UMEI Darcy Ribeiro",
        "UMEI Geraldo Montedônio Bezerra de Menezes",
        "UMEI Jornalista Vilmar Berna",
        "UMEI Maria Luiza da Cunha Sampaio",
        "UMEI Profᵃ. Margareth Flores",
        "UMEI Senador Vasconcelos Torres",
    ],
    "Região Oceânica": [
        "E.M. Eulália da Silveira Bragança",
        "E.M. Francisco Portugal Neves",
        "E.M. Maralegre",
        "E.M. Prof. Dario de Souza Castello",
        "E.M. Prof. Marcos Waldemar de F. Reis",
        "NAEI Ângela Fernandes",
        "UMEI Doutor Paulo César Pimentel",
        "UMEI Lizete Fernandes Maciel",
        "UMEI Olga Benário Prestes",
        "UMEI Profᵃ. Áurea Trindade Pimentel de Menezes",
        "UMEI Profᵃ. Nina Rita Torres",
        "UMEI Profᵃ. Odete Rosa da Mota",
        "UMEI Vale Feliz",
    ],
}


def _chave(nome: str) -> str:
    """Ignora acentos, pontuação e caracteres invisíveis na comparação."""
    texto = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", texto.lower())


_TERRITORIO_POR_CHAVE = {
    _chave(escola): territorio
    for territorio, escolas in ESCOLAS_POR_TERRITORIO.items()
    for escola in escolas
}


def territorio_da_escola(nome: str) -> str:
    return _TERRITORIO_POR_CHAVE.get(_chave(nome), SEM_TERRITORIO)
