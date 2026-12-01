import random
import os
import pygame 

LARGURA, ALTURA = 900, 600
QNTD_ALVOS = 3
raio_max = 40
vida = 1.5
DURACAO = 30
ARQUIVO_RECORDES = "recordes.txt"

NIVEIS = [
    ["Fácil", 45, 2.0],
    ["Médio", 35, 1.5],
    ["Difícil", 25, 1.0]
]

pygame.init()
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Mira Treino")
relogio = pygame.time.Clock()
pygame.mouse.set_visible(False)
imagem_alvo = pygame.image.load("alvo.png").convert_alpha()
fonte = pygame.font.SysFont("arial", 28)
fonte_titulo = pygame.font.SysFont("arial", 64, bold=True)

def novo_alvo(agora):
    x = random.randint(raio_max, LARGURA - raio_max)
    y = random.randint(50 + raio_max, ALTURA - raio_max)
    return [x, y, agora]

def raio_atual(alvo, agora):
    idade = agora - alvo[2]
    return raio_max * (1-idade / vida)

def distancia (x1, y1, x2, y2): # distância entre dois pontos
    return((x2 - x1) ** 2 + ((y2 - y1)) ** 2) ** 0.5

def escrever(texto, x, y, cor = "white", f = fonte):
    imagem = f.render(texto, True, cor)
    tela.blit(imagem, imagem.get_rect(center = (x, y)))

def media(lista):
    if len(lista) == 0:
        return 0
    soma = 0
    for valor in lista:
        soma += valor
    return soma / len(lista)

def salvar_recordes():
    with open(ARQUIVO_RECORDES, "w") as arquivo:
        for valor in recordes:
            arquivo.write(str(valor) + "\n")

alvos = []
pontos = 0
acertos = 0
erros = 0
tempos = []
jogando = False
resultado = []
recordes = []
if os.path.exists(ARQUIVO_RECORDES):
    with open(ARQUIVO_RECORDES) as arquivo:
        for texto in arquivo:
            if texto.strip().isdigit():
                recordes.append(int(texto))
while len(recordes) < len(NIVEIS):
    recordes.append(0)


rodando = True 
while rodando:
    agora = pygame.time.get_ticks() / 1000
    mouse = pygame.mouse.get_pos()

    # EVENTOS
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False
        elif evento.type == pygame.KEYDOWN and not jogando and evento.unicode in ["1", "2", "3"]:
            linha = int(evento.unicode) - 1
            nivel = NIVEIS[linha][0]
            raio_max = NIVEIS[linha][1]
            vida = NIVEIS[linha][2]
            alvos = []
            pontos = 0
            acertos = 0
            erros = 0
            tempos = []
            inicio = agora
            jogando = True                          
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1 and jogando:
            mx, my = evento.pos
            acertou = False
            for i in range(len(alvos)):
                r = raio_atual(alvos[i], agora)
                if distancia(mx, my, alvos[i][0], alvos[i][1]) <= r:
                    pontos += 100 + int(100 * r / raio_max)
                    acertos += 1
                    tempos.append(agora - alvos[i][2])
                    alvos.pop(i)
                    acertou = True 
                    break
            if not acertou:
                erros += 1
                pontos = max(0, pontos -25)

    # ATUALIZAR
    if jogando:
        for i in range (len(alvos) -1, -1, -1):
            if raio_atual(alvos[i], agora) <= 0:
                alvos.pop(i)

        while len(alvos) < QNTD_ALVOS:
            alvos.append(novo_alvo(agora))

        if acertos + erros > 0:
            precisao = acertos / (acertos + erros) * 100
        else:
            precisao = 0

        if agora - inicio >= DURACAO:
            jogando = False
            reacao = media(tempos) * 1000
            resultado = [
                f"Nível {nivel}: {pontos} pontos!",
                f"Acertos: {acertos}   Erros: {erros}",
                f"Precisão: {precisao:.0f}%   Reação média: {reacao:.0f} ms",
            ]

            if pontos > recordes[linha]:
                recordes[linha] = pontos
                salvar_recordes()
                resultado.append("NOVO RECORDE!")



    # ALVO
    tela.fill((18, 18, 28))
    if jogando:
        for alvo in alvos:
            r = raio_atual(alvo, agora)
            tamanho = max(1, int(r * 2))

            imagem = pygame.transform.smoothscale(imagem_alvo, (tamanho, tamanho))
            tela.blit(imagem, imagem.get_rect(center =(alvo[0], alvo[1])))

        # PLACAR

        pygame.draw.rect(tela,(32, 32, 48), (0, 0, LARGURA, 50))
        escrever(f"Tempo: {DURACAO - (agora - inicio):.1f}s", 112, 25)
        escrever(f"Pontos: {pontos}", 337, 25, "gold")
        escrever(f"Acertos: {acertos}", 562, 25)
        escrever(f"Precisão: {precisao:.0f}%", 787, 25)
    else:
        escrever("MIRA TREINO", LARGURA / 2, 110, "white", fonte_titulo)
        escrever("Aperte o número do nível para jogar", LARGURA / 2, 190, "gray")
        for i in range(len(NIVEIS)):
            escrever(f"{i + 1} - {NIVEIS[i][0]}   (recorde: {recordes[i]})", LARGURA / 2, 250 + i * 40)
        for i in range(len(resultado)):
            escrever(resultado[i], LARGURA / 2, 420 + i * 40, "gold")

    pygame.draw.circle(tela, "lime", mouse, 12, 2)
    pygame.draw.circle(tela, "lime", mouse, 2)
    pygame.display.flip()
    relogio.tick(60)

pygame.quit()
