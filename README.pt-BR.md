<p align="center"><img src="docs/images/banner.png" alt="Ícones Tahoe para Omarchy"></p>

# omarchy-tahoe-icons

Conjunto de ícones inspirado no macOS Tahoe para o [Omarchy](https://omarchy.org), usando o sistema nativo de conjuntos de ícones.
82 ícones para os apps do Omarchy, web apps, assistentes, ferramentas de desenvolvimento, LibreOffice e lançadores do sistema. São SVGs simples, sem serviço em segundo plano e sem nada mais para instalar.

[English](README.md) · **Português (Brasil)**

```bash
omarchy icons install https://github.com/buhlerr/omarchy-tahoe-icons.git
```

O comando clona o repositório em `~/.config/omarchy/icons/tahoe` e seleciona o conjunto. Nada do repositório é executado.

> Projeto independente, sem vínculo com Apple, Omarchy, Omacom Foundation ou qualquer aplicativo representado. Os logotipos pertencem aos seus donos e só identificam os apps.

## Prévia

![Ícones em destaque](docs/images/hero.png)

## Antes e depois

![Conjunto padrão do Omarchy comparado ao Tahoe](docs/images/before-after.png)

## Galeria

![Todos os ícones](docs/images/gallery.png)

<details><summary>Dock e launcher (ilustrações), fundos claro e escuro</summary>

![Ilustração de dock](docs/images/dock.png)
![Ilustração de launcher](docs/images/launcher.png)
![Fundo escuro](docs/images/preview-dark.png)
![Fundo claro](docs/images/preview-light.png)

</details>

## Funcionalidades

- Conjunto nativo do Omarchy: aparece no launcher do Omarchy e troca com `omarchy icons set`.
- Um só visual: 26 ícones do [MacTahoe](https://github.com/vinceliuice/MacTahoe-icon-theme) e 56 desenhados na mesma grade.
- SVGs autocontidos. Não é preciso instalar o MacTahoe.
- [Procedência e licença](provenance.toml) de cada arquivo.
- Ferramentas opcionais de auditoria, ícones extras, personalização local e rollback.

## Compatibilidade

| | |
| --- | --- |
| Omarchy | Testado na 4.6.3. Exige uma versão com `omarchy icons`. |
| Launchers | Os que leem o tema `hicolor`, onde o Omarchy liga o conjunto. Um tema GTK ou Qt ativo com ícone de mesmo nome tem prioridade. |
| Ferramentas | Python 3.11+. `rsvg-convert` e ImageMagick para emoldurar ícones de outros apps. systemd para o observador. [MacTahoe](https://github.com/vinceliuice/MacTahoe-icon-theme) é opcional. |

Apps que o pacote não desenha continuam com o próprio ícone.

## Básica ou completa

| | Básica | Completa |
| --- | --- | --- |
| Instalação | `omarchy icons install` | Básica, mais `tahoe-icons sync --set` |
| Exige | Omarchy | Python 3.11+, `rsvg-convert`, ImageMagick |
| Os 82 ícones | Sim | Sim |
| Seus outros apps | Ficam com o próprio ícone | O próprio ícone num bloco Tahoe |
| 13 nomes, como navegador, calculadora, mapas e impressora | Desenhos deste projeto | Os do MacTahoe, se você instalou esse tema |

O pacote desenha esses 13 porque as versões do MacTahoe seguem a arte da Apple. Veja [a lista](THIRD_PARTY.md#stand-ins-for-apple-style-artwork-13-names).

## Instalação manual

```bash
git clone https://github.com/buhlerr/omarchy-tahoe-icons.git
cd omarchy-tahoe-icons
./install.sh --dry-run
./install.sh --set
```

Sem sudo. Não substitui um conjunto que não foi escrito por ela e preserva arquivos que você alterou.

## Ferramentas opcionais

O pacote não precisa delas. Para ter o comando `tahoe-icons` a partir da instalação nativa:

```bash
~/.config/omarchy/icons/tahoe/bin/tahoe-icons install --with-tools
```

| Comando | O que faz |
| --- | --- |
| `tahoe-icons audit` | Lista seus lançadores e como cada ícone é resolvido |
| `tahoe-icons sync --set` | Monta e seleciona o `tahoe-local`: o pacote, suas substituições e ícones para os outros apps |
| `tahoe-icons watch enable` | Roda o `sync` quando apps são instalados (desligado por padrão) |
| `tahoe-icons rollback` | Desfaz a última mudança |
| `tahoe-icons preview` | Gera uma folha de contato |
| `tahoe-icons theme` | Publica o `tahoe-local` como tema Freedesktop (não altera configurações) |
| `tahoe-icons launchers list` | Mostra lançadores cujo `Icon=` é um caminho. `apply <id>` altera um, só a pedido |

Todo comando que escreve aceita `--dry-run`; `--help` mostra o restante. As mensagens das ferramentas são em inglês.

O `sync` põe o ícone de cada app não coberto num bloco Tahoe e liga 13 nomes ao tema MacTahoe, se você o instalou. Isso acontece só no seu computador; desligue com `--no-adapt` e `--no-mactahoe`.

## Atualização

```bash
omarchy icons update
```

Se usa as ferramentas, rode `tahoe-icons sync` depois. Na instalação manual, `git pull` e `./install.sh` de novo.

## Personalização

Guarde suas mudanças fora do clone, para as atualizações continuarem funcionando:

- `~/.config/omarchy-tahoe-icons/overrides/<nome do Icon=>.svg` troca um ícone.
- `~/.config/omarchy-tahoe-icons/map.toml` escolhe a origem de cada nome:

```toml
[icons]
"meuapp" = "file:~/Imagens/meuapp.svg"
"firefox" = "mactahoe:firefox"
"foot" = "original"   # mantém o ícone do próprio app
```

Depois rode `tahoe-icons sync --set`.

## Pedir um ícone

Abra um [pedido de ícone](.github/ISSUE_TEMPLATE/icon_request.yml) com o nome do app, o valor de `Icon=` e o link do projeto e da licença.

```bash
grep -r '^Icon=' /usr/share/applications ~/.local/share/applications
```

## Contribuir

Veja [CONTRIBUTING.md](CONTRIBUTING.md) e, para agentes de código, [AGENTS.md](AGENTS.md). Issues em português são bem-vindas.

## Crie ícones com seu agente de IA

Clone o repositório, abra em qualquer agente e cole um destes.

**Um ícone**
```text
Leia o AGENTS.md. Crie um ícone Tahoe para o app do desktop entry <caminho ou nome>.
Descubra o Icon=, verifique a licença do logo, desenhe em tools/build_icons.py,
registre em provenance.toml, rode as verificações e mostre em 32 e 128 px.
Se a licença do logo não permitir claramente redistribuir, pare e me avise.
```

**Apps sem cobertura**
```text
Leia o AGENTS.md. Rode `bin/tahoe-icons audit --json` e liste o que o conjunto não cobre.
Separe em: pode ser desenhado e compartilhado, só local (diga qual licença ou termo impede), não vale a pena.
Não altere nada antes de eu escolher.
```

**Uma coleção**
```text
Leia o AGENTS.md. Desenhe ícones para: <lista>. Verifique antes a licença de cada logo e pule os que
não permitem redistribuição. Mantenha uma família visual e silhuetas distintas.
Mostre uma folha de contato antes de concluir.
```

**Auditoria visual**
```text
Leia o AGENTS.md. Renderize todos os SVGs em 24, 32 e 128 px em fundo claro e escuro.
Aponte problemas de cantos, padding óptico, peso, contraste, legibilidade e ícones parecidos demais.
Proponha correções e não mexa no que está bom.
```

**Preparar uma contribuição**
```text
Leia o AGENTS.md e o CONTRIBUTING.md. Revise minhas mudanças, rode as verificações, confirme que não há
caminho ou nome pessoal em nenhum arquivo e escreva a descrição do pull request. Não faça push.
```

## Solução de problemas

| Problema | Solução |
| --- | --- |
| Os ícones não mudaram | `omarchy icons current`; depois `omarchy icons set tahoe` |
| Um app continua com o ícone antigo | Rode `tahoe-icons audit`. Procure `Icon=` com caminho absoluto, arquivo em `~/.icons` ou arquivo seu em `~/.local/share/icons/hicolor` |
| `icon set 'tahoe' already exists and was not installed from git` | Mova ou remova a pasta antiga em `~/.config/omarchy/icons` |
| `has local changes` ao reinstalar | Guarde mudanças na pasta de configuração, não no clone |
| Launcher ou dock mostra a arte antiga | Reinicie-o; alguns guardam ícones na memória |

## Desinstalação

```bash
tahoe-icons uninstall        # só se usou as ferramentas ou o install.sh
omarchy icons remove tahoe   # para a instalação nativa
```

Nessa ordem. Só são removidos os arquivos que as ferramentas escreveram.

## Limitações conhecidas

- Alguns donos de marca pedem aprovação antes do uso do logotipo, e nenhum aprovou estes ícones. Veja [Brands shown](THIRD_PARTY.md#brands-shown).
- As cores são fixas e não seguem o tema do Omarchy.
- Lançadores com `Icon=` em caminho absoluto não são alcançados por nenhum conjunto.
- As imagens de dock e launcher são ilustrações. Nem todos os launchers e docks de terceiros foram testados com este pacote.

## Créditos e licenças

Por Vitor Rau. O projeto é [GPL-3.0](LICENSE). Desenhos baseados em trabalhos MIT, Apache 2.0 e CC BY-SA 4.0 mantêm essas licenças: veja [NOTICE](NOTICE) e [THIRD_PARTY.md](THIRD_PARTY.md).
Várias composições seguem o conjunto Papercraft do [Omarchy](https://github.com/omacom/omarchy) (MIT). 26 ícones são cópias sem alteração do [MacTahoe](https://github.com/vinceliuice/MacTahoe-icon-theme), de Vince Liuice (GPL-3.0).
