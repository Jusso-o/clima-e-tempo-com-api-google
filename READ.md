# Widget de Clima e Hora (Windows)

Um cartão flutuante que fica no canto da sua tela, mostrando a hora local e o
clima atual do lugar onde você está, usando a **Google Weather API**.

---

## 1. Pegue uma API Key gratuita do Google (Maps Demo Key)

Para testar sem precisar cadastrar cartão de crédito:

1. Acesse: https://developers.google.com/maps/documentation/weather/demo-key
2. Clique no botão **"Get a Demo Key"** (faça login com sua conta Google).
3. Aceite os termos da **Maps Demo Key** — a chave aparece na tela na hora,
   e também chega por e-mail com instruções de como recuperá-la depois.
4. Copie a chave gerada (uma sequência de letras/números).

> Essa chave de demonstração é só para testes/prototipagem (tem limite diário
> de uso). Quando quiser usar "de verdade", crie uma chave padrão com
> cobrança ativada — a Weather API tem 10.000 chamadas gratuitas por mês por
> tipo de consulta: https://developers.google.com/maps/documentation/weather/get-api-key

## 2. Instale o Python (se ainda não tiver)

Baixe em https://www.python.org/downloads/ (marque a opção **"Add Python to
PATH"** durante a instalação).

## 3. Instale a única dependência externa

Abra o **Prompt de Comando** (cmd) e digite:

```
pip install requests
```

## 4. Configure a chave no script

Abra o arquivo `weather_widget.py` em qualquer editor de texto (Bloco de
Notas serve) e troque esta linha, perto do topo do arquivo:

```python
GOOGLE_API_KEY = "COLE_SUA_API_KEY_AQUI"
```

por:

```python
GOOGLE_API_KEY = "AIzaSy...sua_chave_real..."
```

## 5. Rode o widget

No Prompt de Comando, dentro da pasta onde está o arquivo:

```
python weather_widget.py
```

O cartão aparece no canto inferior direito da tela. Você pode:

- **Arrastar** clicando e segurando com o botão esquerdo do mouse.
- **Fechar** clicando no "×" no canto superior direito, ou pressionando `Esc`.

Se quiser que ele abra sem a janelinha preta do console atrás, rode com:

```
pythonw weather_widget.py
```

## 6. (Opcional) Abrir automaticamente junto com o Windows

1. Pressione `Win + R`, digite `shell:startup` e dê Enter.
2. Crie um atalho nessa pasta apontando para:
   `C:\Caminho\Para\pythonw.exe C:\Caminho\Para\weather_widget.py`
3. Pronto — o widget vai abrir sempre que você ligar o computador.

## Como funciona por baixo dos panos

- **Hora**: usa o relógio do próprio Windows (`datetime.now()`), por isso já
  sai certinha no seu fuso horário, sem precisar de internet.
- **Localização**: na primeira execução, descobre automaticamente sua
  latitude/longitude e cidade pelo seu IP, usando o serviço gratuito
  `ip-api.com` (não precisa de chave).
- **Clima**: a cada 15 minutos, consulta o endpoint `currentConditions` da
  Google Weather API (`weather.googleapis.com`) com essas coordenadas.

## Melhorias futuras

- Mostrar previsão das próximas horas/dias (`forecast.days` / `forecast.hours`).
- Trocar a detecção por IP por uma localização fixa (digitando sua cidade).
- Fazer o widget ficar realmente "atrás" dos ícones do desktop, como o
  Rainmeter faz (precisa de uma integração mais avançada com o Windows via
  `pywin32`).
- Empacotar como um `.exe` com `pyinstaller`, para não precisar do Python
  instalado.
