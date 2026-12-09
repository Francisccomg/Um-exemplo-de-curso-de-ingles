
import tkinter as tk
from tkinter import ttk
import sounddevice as sd
import numpy as np
from scipy.io import wavfile
import speech_recognition as sr
import pyttsx3
import random
import threading
import string
import os

# ==========================================
# CONFIGURACOES
# ==========================================

sample_rate = 44100
recognizer = sr.Recognizer()

RODADAS = 10
ARQUIVO_RECORDE = "recorde.txt"

# Banco de palavras: portugues e ingles

banco = {
    "Animais": {
        "Facil": [
            ("gato", "cat"),
            ("cachorro", "dog"),
            ("pato", "duck"),
            ("peixe", "fish")
        ],
        "Medio": [
            ("borboleta", "butterfly"),
            ("macaco", "monkey"),
            ("coelho", "rabbit"),
            ("tartaruga", "turtle")
        ],
        "Dificil": [
            ("esquilo", "squirrel"),
            ("crocodilo", "crocodile"),
            ("rinoceronte", "rhinoceros"),
            ("morcego", "bat")
        ]
    },

    "Comidas": {
        "Facil": [
            ("maçã", "apple"),
            ("pão", "bread"),
            ("leite", "milk"),
            ("queijo", "cheese")
        ],
        "Medio": [
            ("morango", "strawberry"),
            ("abacaxi", "pineapple"),
            ("biscoito", "cookie"),
            ("cenoura", "carrot")
        ],
        "Dificil": [
            ("panqueca", "pancake"),
            ("berinjela", "eggplant"),
            ("alcachofra", "artichoke"),
            ("mirtilo", "blueberry")
        ]
    },

    "Tecnologia": {
        "Facil": [
            ("computador", "computer"),
            ("telefone", "phone"),
            ("jogo", "game"),
            ("internet", "internet")
        ],
        "Medio": [
            ("teclado", "keyboard"),
            ("impressora", "printer"),
            ("controle", "controller"),
            ("carregador", "charger")
        ],
        "Dificil": [
            ("desenvolvedor", "developer"),
            ("programação", "programming"),
            ("inteligência artificial", "artificial intelligence"),
            ("dispositivo", "device")
        ]
    },

    "Escola": {
        "Facil": [
            ("livro", "book"),
            ("lápis", "pencil"),
            ("caneta", "pen"),
            ("mesa", "desk")
        ],
        "Medio": [
            ("professor", "teacher"),
            ("caderno", "notebook"),
            ("borracha", "eraser"),
            ("mochila", "backpack")
        ],
        "Dificil": [
            ("conhecimento", "knowledge"),
            ("experiência", "experience"),
            ("biblioteca", "library"),
            ("matemática", "mathematics")
        ]
    },

    "Objetos": {
        "Facil": [
            ("casa", "house"),
            ("porta", "door"),
            ("cadeira", "chair"),
            ("janela", "window")
        ],
        "Medio": [
            ("espelho", "mirror"),
            ("garrafa", "bottle"),
            ("tesoura", "scissors"),
            ("relógio", "clock")
        ],
        "Dificil": [
            ("guarda-chuva", "umbrella"),
            ("travesseiro", "pillow"),
            ("chaveiro", "keychain"),
            ("cobertor", "blanket")
        ]
    }
}


# ==========================================
# FUNCOES AUXILIARES
# ==========================================

def limpar_texto(texto):
    texto = texto.lower().strip()

    for sinal in string.punctuation:
        texto = texto.replace(sinal, "")

    return texto


def ler_recorde():
    if os.path.exists(ARQUIVO_RECORDE):
        try:
            with open(ARQUIVO_RECORDE, "r") as arquivo:
                return int(arquivo.read())
        except:
            return 0

    return 0


def salvar_recorde(valor):
    with open(ARQUIVO_RECORDE, "w") as arquivo:
        arquivo.write(str(valor))


# ==========================================
# APLICATIVO
# ==========================================

class EnglishChallenge:

    def __init__(self, root):

        self.root = root
        self.root.title("English Challenge")
        self.root.geometry("650x650")
        self.root.resizable(False, False)
        self.root.configure(bg="#172554")

        self.pontos = 0
        self.sequencia = 0
        self.acertos = 0
        self.rodada = 0
        self.erros = 0
        self.tentativas = 3
        self.duracao = 6
        self.jogando = False

        self.recorde = ler_recorde()

        # TITULO

        self.titulo = tk.Label(
            root,
            text="🎮 ENGLISH CHALLENGE",
            font=("Arial", 25, "bold"),
            fg="white",
            bg="#172554"
        )
        self.titulo.pack(pady=15)

        self.subtitulo = tk.Label(
            root,
            text="LEARN • SPEAK • WIN",
            font=("Arial", 12),
            fg="#93C5FD",
            bg="#172554"
        )
        self.subtitulo.pack()

        # CONFIGURACOES

        self.config_frame = tk.Frame(
            root,
            bg="#1E3A8A",
            padx=20,
            pady=15
        )
        self.config_frame.pack(pady=15)

        tk.Label(
            self.config_frame,
            text="Dificuldade:",
            fg="white",
            bg="#1E3A8A"
        ).grid(row=0, column=0, padx=8, pady=8)

        self.dificuldade = ttk.Combobox(
            self.config_frame,
            values=["Facil", "Medio", "Dificil"],
            state="readonly",
            width=13
        )
        self.dificuldade.set("Facil")
        self.dificuldade.grid(row=0, column=1)

        tk.Label(
            self.config_frame,
            text="Categoria:",
            fg="white",
            bg="#1E3A8A"
        ).grid(row=1, column=0, padx=8, pady=8)

        self.categoria = ttk.Combobox(
            self.config_frame,
            values=[
                "Todas",
                "Animais",
                "Comidas",
                "Tecnologia",
                "Escola",
                "Objetos"
            ],
            state="readonly",
            width=13
        )
        self.categoria.set("Todas")
        self.categoria.grid(row=1, column=1)

        tk.Label(
            self.config_frame,
            text="Modo:",
            fg="white",
            bg="#1E3A8A"
        ).grid(row=2, column=0, padx=8, pady=8)

        self.modo = ttk.Combobox(
            self.config_frame,
            values=[
                "Normal",
                "Contra o tempo",
                "Sobrevivencia"
            ],
            state="readonly",
            width=13
        )
        self.modo.set("Normal")
        self.modo.grid(row=2, column=1)

        # INFORMACOES DO JOGO

        self.info = tk.Label(
            root,
            text="Escolha suas opções e comece a jogar!",
            font=("Arial", 12),
            fg="white",
            bg="#172554"
        )
        self.info.pack(pady=8)

        self.pontuacao = tk.Label(
            root,
            text="⭐ Pontos: 0     🏆 Recorde: " + str(self.recorde),
            font=("Arial", 14, "bold"),
            fg="#FACC15",
            bg="#172554"
        )
        self.pontuacao.pack(pady=8)

        self.palavra = tk.Label(
            root,
            text="🇧🇷 Sua palavra aparecerá aqui!",
            font=("Arial", 22, "bold"),
            fg="#93C5FD",
            bg="#172554",
            wraplength=570
        )
        self.palavra.pack(pady=25)

        self.resultado = tk.Label(
            root,
            text="",
            font=("Arial", 14, "bold"),
            fg="white",
            bg="#172554",
            wraplength=580
        )
        self.resultado.pack(pady=10)

        # BOTOES

        self.iniciar = tk.Button(
            root,
            text="▶ INICIAR JOGO",
            font=("Arial", 14, "bold"),
            bg="#22C55E",
            fg="white",
            width=22,
            command=self.iniciar_jogo
        )
        self.iniciar.pack(pady=10)

        self.microfone = tk.Button(
            root,
            text="🎤 FALAR AGORA",
            font=("Arial", 13, "bold"),
            bg="#2563EB",
            fg="white",
            width=22,
            command=self.gravar,
            state="disabled"
        )
        self.microfone.pack(pady=8)

        self.audio = tk.Button(
            root,
            text="🔊 OUVIR PRONUNCIA",
            font=("Arial", 12),
            bg="#7C3AED",
            fg="white",
            width=22,
            command=self.ouvir_palavra,
            state="disabled"
        )
        self.audio.pack(pady=8)

        self.proximo = tk.Button(
            root,
            text="➡ PROXIMA PALAVRA",
            font=("Arial", 12, "bold"),
            bg="#F59E0B",
            fg="white",
            width=22,
            command=self.proxima_rodada,
            state="disabled"
        )
        self.proximo.pack(pady=8)

        self.rodape = tk.Label(
            root,
            text="💡 Acerte palavras, faça sequências e conquiste pontos!",
            font=("Arial", 10),
            fg="#BFDBFE",
            bg="#172554"
        )
        self.rodape.pack(side="bottom", pady=15)

        # TEXTO ANIMADO DO COMBO
        self.combo_label = tk.Label(
            root,
            text="",
            font=("Arial", 18, "bold"),
            fg="#FACC15",
            bg="#172554"
        )
        self.combo_animacao_id = 0

    # ======================================
    # ANIMACAO DO COMBO
    # ======================================

    def animar_combo(self):
        if self.sequencia < 2:
            return

        self.combo_animacao_id += 1
        self.combo_label.config(
            text="🔥 COMBO x" + str(self.sequencia) + "! 🔥"
        )
        self.combo_label.place(relx=0.5, rely=0.53, anchor="center")
        self._passo_combo(self.combo_animacao_id, 0)

    def _passo_combo(self, identificador, etapa):
        if identificador != self.combo_animacao_id:
            return

        tamanhos = [18, 25, 34, 30, 26]
        cores = ["#FACC15", "#FB923C", "#FDE047", "#F59E0B", "#FACC15"]

        if etapa < len(tamanhos):
            self.combo_label.config(
                font=("Arial", tamanhos[etapa], "bold"),
                fg=cores[etapa]
            )
            self.root.after(
                110,
                lambda: self._passo_combo(identificador, etapa + 1)
            )
        else:
            self.root.after(850, self.combo_label.place_forget)

    # ======================================
    # INICIAR JOGO
    # ======================================

    def iniciar_jogo(self):

        self.pontos = 0
        self.sequencia = 0
        self.acertos = 0
        self.rodada = 0
        self.erros = 0
        self.jogando = True

        nivel = self.dificuldade.get()
        categoria = self.categoria.get()

        if categoria == "Todas":
            self.lista = []

            for nome in banco:
                self.lista.extend(banco[nome][nivel])

        else:
            self.lista = banco[categoria][nivel][:]

        self.baralho = []

        self.config_frame.pack_forget()
        self.iniciar.config(state="disabled")
        self.proximo.config(state="disabled")

        self.pontuacao.config(
            text="⭐ Pontos: 0     🏆 Recorde: " + str(self.recorde)
        )

        self.proxima_rodada()

    # ======================================
    # ESCOLHER PALAVRA
    # ======================================

    def escolher_palavra(self):

        if len(self.baralho) == 0:
            self.baralho = self.lista[:]
            random.shuffle(self.baralho)

        return self.baralho.pop()

    # ======================================
    # PROXIMA RODADA
    # ======================================

    def proxima_rodada(self):

        if not self.jogando:
            return

        if self.rodada >= RODADAS:
            self.finalizar_jogo()
            return

        self.rodada += 1

        self.atual = self.escolher_palavra()
        self.traducao = self.atual[0]
        self.resposta_certa = self.atual[1]

        modo = self.modo.get()

        if modo == "Normal":
            self.tentativas = 3
            self.duracao = 6

        elif modo == "Contra o tempo":
            self.tentativas = 1
            self.duracao = 5

        else:
            self.tentativas = 1
            self.duracao = 6

        self.palavra.config(
            text="🇧🇷 Fale em inglês:\n\n" + self.traducao.upper()
        )

        self.info.config(
            text="RODADA " + str(self.rodada) + " DE " + str(RODADAS)
            + "  |  Tentativas: " + str(self.tentativas)
        )

        self.resultado.config(text="🎤 Pressione o microfone e pronuncie!")

        if self.rodada % 3 == 0:
            self.resultado.config(
                text="🎁 DESAFIO SURPRESA! Esta rodada vale bônus!"
            )

        self.microfone.config(state="normal")
        self.audio.config(state="disabled")
        self.proximo.config(state="disabled")

    # ======================================
    # GRAVAR VOZ
    # ======================================

    def gravar(self):

        if not self.jogando:
            return

        self.microfone.config(state="disabled")
        self.resultado.config(
            text="🔴 Gravando... fale a palavra em inglês!"
        )

        threading.Thread(
            target=self.processar_audio,
            daemon=True
        ).start()

    def processar_audio(self):

        try:
            recording = sd.rec(
                int(self.duracao * sample_rate),
                samplerate=sample_rate,
                channels=1,
                dtype="int16"
            )

            sd.wait()

            wavfile.write(
                "output.wav",
                sample_rate,
                recording
            )

            with sr.AudioFile("output.wav") as source:
                audio_gravado = recognizer.record(source)

            texto = recognizer.recognize_google(
                audio_gravado,
                language="en-US"
            )

            self.root.after(
                0,
                lambda: self.verificar_resposta(texto)
            )

        except sr.UnknownValueError:
            self.root.after(
                0,
                lambda: self.falha_audio(
                    "Não consegui entender. Tente falar mais alto!"
                )
            )

        except sr.RequestError:
            self.root.after(
                0,
                lambda: self.falha_audio(
                    "Erro de internet ou serviço de reconhecimento."
                )
            )

        except Exception as erro:
            self.root.after(
                0,
                lambda: self.falha_audio(
                    "Erro no microfone: " + str(erro)
                )
            )

    # ======================================
    # VERIFICAR RESPOSTA
    # ======================================

    def verificar_resposta(self, texto):

        if not self.jogando:
            return

        texto = limpar_texto(texto)
        correta = limpar_texto(self.resposta_certa)

        self.microfone.config(state="disabled")

        self.resultado.config(
            text="🗣️ O aplicativo ouviu: " + texto
        )

        if texto == correta:

            self.pontos += 10
            self.acertos += 1
            self.sequencia += 1

            # Mostra a animacao a partir de 2 acertos seguidos
            self.animar_combo()

            mensagem = "✅ CORRETO! +10 PONTOS!"

            if self.sequencia >= 3:
                self.pontos += 5
                mensagem += "\n🔥 BÔNUS DE SEQUÊNCIA! +5"

            if self.rodada % 3 == 0:
                self.pontos += 10
                mensagem += "\n🎁 DESAFIO SURPRESA! +10"

            self.resultado.config(
                text=mensagem + "\nA palavra era: "
                + self.resposta_certa,
                fg="#4ADE80"
            )

            self.proximo.config(state="normal")
            self.audio.config(state="normal")

        else:

            self.tentativas -= 1
            self.erros += 1
            self.sequencia = 0

            self.resultado.config(
                text="❌ Não foi dessa vez!\n"
                + "Você disse: " + texto,
                fg="#F87171"
            )

            if self.tentativas > 0:

                self.info.config(
                    text="Você ainda tem "
                    + str(self.tentativas) + " tentativa(s)!"
                )

                self.microfone.config(state="normal")

            else:

                self.resultado.config(
                    text="❌ RESPOSTA INCORRETA!\n"
                    + "Resposta: " + self.resposta_certa,
                    fg="#F87171"
                )

                self.audio.config(state="normal")

                if self.modo.get() == "Sobrevivencia":
                    self.root.after(1500, self.finalizar_jogo)
                else:
                    self.proximo.config(state="normal")

        self.atualizar_pontuacao()

    # ======================================
    # ERRO DE AUDIO
    # ======================================

    def falha_audio(self, mensagem):

        if not self.jogando:
            return

        self.resultado.config(
            text="⚠️ " + mensagem,
            fg="#FACC15"
        )

        self.microfone.config(state="normal")

    # ======================================
    # PONTUACAO
    # ======================================

    def atualizar_pontuacao(self):

        if self.pontos > self.recorde:
            self.recorde = self.pontos
            salvar_recorde(self.recorde)

        self.pontuacao.config(
            text="⭐ Pontos: " + str(self.pontos)
            + "     🏆 Recorde: " + str(self.recorde)
        )

    # ======================================
    # PRONUNCIA CORRETA
    # ======================================

    def ouvir_palavra(self):

        palavra = self.resposta_certa

        self.audio.config(state="disabled")

        threading.Thread(
            target=self.falar_audio,
            args=(palavra,),
            daemon=True
        ).start()

    def falar_audio(self, palavra):

        try:
            engine = pyttsx3.init()
            engine.setProperty("rate", 130)

            vozes = engine.getProperty("voices")

            for voz in vozes:
                if "english" in voz.name.lower():
                    engine.setProperty("voice", voz.id)
                    break

            engine.say(palavra)
            engine.runAndWait()
            engine.stop()

        except Exception:
            pass

        self.root.after(
            0,
            lambda: self.audio.config(
                state="normal" if self.jogando else "disabled"
            )
        )

    # ======================================
    # FIM DE JOGO
    # ======================================

    def finalizar_jogo(self):

        if not self.jogando:
            return

        self.jogando = False

        self.microfone.config(state="disabled")
        self.audio.config(state="disabled")
        self.proximo.config(state="disabled")

        aproveitamento = int(
            (self.acertos / self.rodada) * 100
        )

        mensagem = (
            "🏆 FIM DE JOGO!\n\n"
            + "Pontuação: " + str(self.pontos) + "\n"
            + "Acertos: " + str(self.acertos) + "\n"
            + "Erros: " + str(self.erros) + "\n"
            + "Aproveitamento: " + str(aproveitamento) + "%\n\n"
        )

        if self.pontos >= 100:
            mensagem += "🌟 INCRÍVEL! Você é um mestre do inglês!"

        elif self.pontos >= 60:
            mensagem += "👏 Muito bem! Continue praticando!"

        else:
            mensagem += "💪 Continue treinando! Você consegue!"

        self.palavra.config(text="🎉 PARABÉNS!")
        self.resultado.config(
            text=mensagem,
            fg="#FACC15"
        )

        self.info.config(text="Partida encerrada!")

        self.atualizar_pontuacao()

        self.iniciar.config(
            text="🔄 JOGAR NOVAMENTE",
            state="normal"
        )

        self.config_frame.pack(pady=15)


# ==========================================
# EXECUTAR APLICATIVO
# ==========================================

janela = tk.Tk()
jogo = EnglishChallenge(janela)

janela.mainloop()
            