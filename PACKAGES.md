# 📦 Пакеты репозитория arcticlore/candy

Установка: `sudo dnf install dnf-plugins-core && sudo dnf copr enable arcticlore/candy`

<!-- Файл собирается из pkgs.json: bin/gen_packages_md.py. Руками не править. -->

## Каталог

| Пакет | Описание | Запуск | Источник |
|---|---|---|---|
| **bb** | Демо ASCII-арта высокого разрешения (витрина aalib) | `bb — демо, выход Esc` | https://deb.debian.org/debian/pool/main/b/bb/bb_1.3rc1.orig.tar.gz |
| **diagon** | Interactive ASCII diagram generator (math/tree/table/flow) | `diagon math — интерактивные ASCII-диаграммы` | github.com/ArthurSonzogni/Diagon |
| **dvd-term** | Скринсейвер «летающий логотип DVD» в терминале | `dvd-term — выход Q` | github.com/alefnull/dvd-term |
| **hollywood** | Fill your console with Hollywood melodrama technobabble | `hollywood — консоль хакера из кино (нужен byobu)` | github.com/dustinkirkland/hollywood |
| **krabby** | Печать спрайтов покемонов в терминале | `krabby random — для .bashrc` | github.com/yannjor/krabby |
| **Rio** | Hardware-accelerated terminal emulator focused on typography | — | github.com/raphamorim/rio |
| **shuffle** | ASCII-арт с эффектом перемешивания | `shuffle file.ascii` | github.com/Lennart1978/shuffle |
| **colorls** | Prettifies ls output with colors and font-awesome icons | `colorls — красивый ls (нужен Nerd Font)` | github.com/athityakumar/colorls |
| **peaclock** | Часы/секундомер/таймер с цветными цифрами | `peaclock` | github.com/octobanana/peaclock |
| **pokete** | Покемоны в терминале (полноценная игра) | `pokete` | github.com/lxgr-linux/pokete |
| **zellij** | Terminal workspace with panels, plugins and layouts | `zellij — мультиплексор, Ctrl+p для помощи` | github.com/zellij-org/zellij |
| **gittype** | Тренажёр печати на коде твоих репозиториев | `gittype в каталоге репо` | github.com/unhappychoice/gittype |
| **rmpc** | Красивый TUI клиент MPD | `rmpc — нужен запущенный mpd` | github.com/mierak/rmpc |
| **systeroid** | sysctl(8) с TUI-графикой | `systeroid --tui` | github.com/orhun/systeroid |
| **termusic** | TUI музыкальный плеер (mpv/ytdlp) | — | github.com/tramhao/termusic |
| **zenith** | Системный дашборд: CPU/GPU/сеть/диски графиками | `zenith` | github.com/bvaisvil/zenith |
| **himalaya** | Email-клиент целиком в CLI | `himalaya list — письма в терминале` | github.com/pimalaya/himalaya |
| **rickrollrc** | Rick Astley rickrolls your terminal | — | github.com/keroserene/rickrollrc |
| **video-to-ascii** | Играть видео прямо в терминале ASCII-символами | `video-to-ascii -f clip.mp4 — нужны ffmpeg и portaudio` | — |
| **choose** | Умный cut на Rust | — | github.com/theryangeary/choose |
| **flavours** | Manager and builder for Base16 base00-FF schemes | `flavours apply gruvbox-dark` | github.com/Misterio77/flavours |
| **linuxwave** | Generate music from the entropy of Linux | `linuxwave -o out.wav — музыка из энтропии` | github.com/orhun/linuxwave |
| **oh-my-zsh** | Framework for managing zsh configuration with 300+ plugins | `экспортируй ZSH=/usr/share/oh-my-zsh и source oh-my-zsh.sh в ~/.zshrc` | github.com/ohmyzsh/ohmyzsh |
| **powerlevel10k** | Zsh theme focused on speed, flexibility and out-of-box UX | `echo 'source /usr/share/powerlevel10k/powerlevel10k.zsh-theme' >> ~/.zshrc` | github.com/romkatv/powerlevel10k |
| **pure** | Pretty, minimal and fast ZSH prompt | `npm-глобал: добавь 'prompt pure' через antigen/zplug` | github.com/sindresorhus/pure |
| **pywal** | Generate and change color-schemes on the fly | `wal -i обои.jpg — палитра из картинки` | — |
| **tint** | Terminal theme switcher with live preview | `tint dracula — сменить тему терминала; tint -l список` | github.com/corygabrielsen/tint |
| **wallust** | Generate colorschemes from images (pywal successor) | `wallust run обои.jpg` | codeberg.org/explosion-mental/wallust |
| **artem** | Convert images from multiple formats to ASCII art | `artem photo.jpg — картинка в ASCII` | github.com/FineFindus/artem |
| **cadubi** | Creative ASCII drawing utility | `cadubi — рисование ASCII` | github.com/statico/cadubi |
| **durdraw** | ANSI/ASCII and Unicode art editor with animation | `durdraw — редактор ANSI-арта` | github.com/cmang/durdraw |
| **jp2a** | Convert JPG/PNG images to ASCII art | `jp2a photo.jpg --width=80` | github.com/Talinx/jp2a |
| **parrotsay** | Party parrot says things in your terminal | `parrotsay 'Привет!'` | — |
| **ponysay** | cowsay reimplemention for ponies, 256-color | `ponysay 'Привет!' или ponysay -l список пони` | github.com/erkin/ponysay |
| **process-compose** | Оркестратор локальных процессов по YAML, как compose без контейнеров | `process-compose up — поднять стек из process-compose.yaml` | github.com/F1bonacc1/process-compose |
| **pscircle** | Visualize processes as a circular tree wallpaper | `pscircle --output=pscircle.png — процессы кругом` | gitlab.com/mildlyparallel/pscircle |
| **ricksay** | Rick and Morty quotes of the day (cowsay clone) | `ricksay — цитата Рика и Морти` | github.com/kochie/ricksay |
| **scrap-engine** | A 2D ascii game engine for the terminal | `import scrap_engine — терминальный 2D ascii-движок (нужен pokete)` | — |
| **serie** | Граф истории git в виде насыщенного TUI | `serie — визуальный git log в репозитории` | github.com/lusingander/serie |
| **tulizu** | Tool to customize ASCII art in /etc/issue | `tulizu --help — арт для /etc/issue` | github.com/loh-tar/tulizu |
| **viu** | View images right from the terminal | `viu photo.jpg — картинка прямо в терминале` | github.com/atanunq/viu |
| **yosay** | Tell Yeoman what to say, ANSI-art speech bubbles | `yosay 'Привет!'` | github.com/yeoman/yosay |
| **arttime** | ASCII art, clock, timer and time manager for the terminal | `arttime — ASCII-арт+часы; arttime -m сообщение` | github.com/poetaman/arttime |
| **ascii-image-converter** | Конвертация изображений в ASCII-art прямо в терминале | `ascii-image-converter photo.jpg --color` | github.com/TheZoraiz/ascii-image-converter |
| **ascsaver** | Collection of ASCII screensavers (dogs/globe/nasa/star_wars) | — | gitlab.com/mezantrop/ascsaver |
| **cbeams** | Colorful animated beams in the terminal | `cbeams — цветные лучи` | github.com/tartley/cbeams |
| **cli-fx** | Terminal visual effects library in pure bash (glitch/plasma/rain) | `source /usr/share/cli-fx/lib/core.sh — эффекты в своих скриптах` | github.com/lukeslp/cli-fx |
| **ctree** | A Christmas tree right from your terminal | `ctree — новогодняя ёлка` | github.com/gleich/ctree |
| **cyme** | lsusb с красивым выводом и фильтрами | `cyme` | github.com/tuna-f1sh/cyme |
| **dasel** | Запросы и правка JSON/YAML/TOML/XML/CSV одним синтаксисом | `dasel -f config.yaml '.server.port'` | github.com/TomWright/dasel |
| **dive** | Разбор слоёв docker/podman-образа в терминале | `dive образ:тег — что в каком слое` | github.com/wagoodman/dive |
| **duckpond** | Ducks swimming in a pond, in your terminal | `duckpond.sh — утки на пруду` | github.com/gsobell/duckpond.sh |
| **fend** | Калькулятор произвольной точности | `echo '1+2' \| fend` | github.com/printfn/fend |
| **freeze** | Красивые картинки из кода и вывода терминала | `freeze main.go -o out.png` | github.com/charmbracelet/freeze |
| **genact** | Генератор безумной активности — притворись хакером | `genact — Ctrl+C остановить` | github.com/svenstaro/genact |
| **gh-dash** | Дашборд pull request'ов и issue прямо в терминале | `gh-dash — обзор своих PR (нужен настроенный gh)` | github.com/dlvhdr/gh-dash |
| **gh-screensaver** | Screensaver extension for gh (fireworks/starfield/pipes) | `gh screensaver -e fireworks (нужен GitHub CLI)` | github.com/vilmibm/gh-screensaver |
| **gron** | Разворачивает JSON в плоские строки — удобно грепать | `curl -s api \| gron \| grep token` | github.com/tomnomnom/gron |
| **gtop** | Панель мониторинга системы для терминала | `gtop — CPU/RAM/network в одном окне` | github.com/aksakalli/gtop |
| **hexyl** | Шестнадцатеричный просмотр файлов (command-line hex viewer) | `hexyl <файл>` | github.com/sharkdp/hexyl |
| **impala** | Управление Wi-Fi из терминала (бэкенд iwd) | `impala — сети, подключение, пароль` | github.com/pythops/impala |
| **joshuto** | ranger-подобный файловый менеджер (Rust) | — | github.com/kamiyaa/joshuto |
| **lavat** | Lava lamp in the terminal | `lavat — лава-лампа; клавиши +/- меняют скорость` | github.com/AngelJumbo/lavat |
| **lazysql** | TUI-клиент SQL (postgres/mysql/sqlite) в духе lazygit | `lazysql — подключения и запросы` | github.com/jorgerojas26/lazysql |
| **lolcrab** | lolcat с шумом и радугой (Rust) | — | github.com/mazznoer/lolcrab |
| **maze** | Animated maze generator screensaver | `maze.py — генерация лабиринта` | github.com/pipeseroni/maze.py |
| **miniserve** | Отдать файл или каталог по HTTP одной командой | `miniserve ./каталог — раздача на localhost:8080` | github.com/svenstaro/miniserve |
| **mprocs** | Запуск нескольких команд параллельно в одном TUI | `mprocs 'npm run dev' 'cargo watch'` | github.com/pvolok/mprocs |
| **ov** | Терминальный просмотрщик файлов (реализация less в Go) | `ov file\|data — просмотр с подсветкой` | github.com/noborus/ov |
| **oxker** | TUI-мониторинг docker/podman-контейнеров | `oxker — логи и статистика контейнеров` | github.com/mrjackwills/oxker |
| **pipes.rs** | Over-engineered pipes.sh на Rust | — | github.com/lhvy/pipes-rs |
| **pipes.sh** | Animated pipes terminal screensaver | `pipes.sh — трубы-скринсейвер, Esc для выхода` | github.com/pipeseroni/pipes.sh |
| **pipesX** | Animated pipes screensaver, extended edition | `pipesX.sh` | github.com/pipeseroni/pipesX.sh |
| **PyBonsai** | Procedural ASCII bonsai tree generator | `pybonsai — растит бонсай` | — |
| **rainfrog** | TUI-клиент БД (postgres/mysql/sqlite) | `rainfrog --url postgres://…` | github.com/achristmascarl/rainfrog |
| **serpl** | Поиск и замена по проекту в терминале (на базе ripgrep) | `serpl — в корне проекта` | github.com/yassinebridi/serpl |
| **snakes** | Snakes crawling across your terminal | `snakes.pl — змейки` | github.com/pipeseroni/snakes.pl |
| **snowmachine** | Snow in your terminal | `snowmachine — снегопад` | — |
| **systemctl-tui** | Просмотр и управление systemd-юнитами в терминале | `systemctl-tui — список юнитов, логи, start/stop` | github.com/rgwood/systemctl-tui |
| **tabiew** | TUI-просмотр csv/parquet/json датасетов | `tw data.csv` | github.com/shshemi/tabiew |
| **tailspin** | Хайлайтер лог-файлов (tail с подсветкой синтаксиса) | `tailspin -f app.log` | github.com/bensadeh/tailspin |
| **tarts** | Экранные заставки и визуальные эффекты для терминала | `tarts <эффект>` | github.com/oiwn/tarts |
| **taskwarrior-tui** | TUI для taskwarrior (task) | `taskwarrior-tui — требует настроенный task` | github.com/kdheepak/taskwarrior-tui |
| **terminal-parrot** | Party parrot time, in your terminal | `terminal-parrot — танцующий попугай` | github.com/jmhobbs/terminal-parrot |
| **terminaltexteffects** | Terminal text effects engine — анимации печати и эффектов в терминале | `tte "твой текст" — эффекты печати; tte --list-effects` | — |
| **termshot** | Скриншот команды в виде терминального окна | `termshot --out shot.png -- ls -la` | github.com/homeport/termshot |
| **tetro-tui** | Терминальный тетрис с настройками | `tetro-tui` | github.com/Strophox/tetro-tui |
| **tfire** | Fire animation in your terminal | `tfire.sh — огонь` | github.com/tech-chad/tfire |
| **toipe** | Тест скорости печати на Rust, специальный для ( true touch typing ) | `toipe — запуск без аргументов` | github.com/Samyak2/toipe |
| **tspace** | Fly a little spaceship around your terminal | `tspace.sh — кораблик` | github.com/mtklr/tspace |
| **tty-clock** | Digital clock in ncurses | `tty-clock -c -C 4 — часы по центру, цвет 4` | github.com/xorg62/tty-clock |
| **tty-solitaire** | Пасьянс в терминале на ncurses | `ttysolitaire — режим клавиатуры h,j,k,l` | github.com/mpereira/tty-solitaire |
| **ttyper** | Тренажёр слепой печати в терминале | `ttyper — тест слепой печати (ru: --language ru1000)` | github.com/max-niederman/ttyper |
| **ttysvr** | Набор скринсейверов для терминала | — | github.com/cxreiff/ttysvr |
| **typioca** | Минималистичный тест скорости печати | `typioca — печать на скорость` | github.com/bloznelis/typioca |
| **unimatrix** | Матрица из unicode-символов (гибкий аналог cmatrix) | `unimatrix -s 96 — unicode-матрица` | github.com/will8211/unimatrix |
| **weave** | Weaving pattern screensaver | `weave.sh — плетение узоров` | github.com/pipeseroni/weave.sh |
| **xan** | Нарезка, фильтрация и статистика по CSV в терминале | `xan view data.csv — таблица без выхода из консоли` | github.com/medialab/xan |
| **xplr** | Гибкий файловый менеджер в терминале со скриптами на Lua | `xplr — навигация, Lua-конфиг` | github.com/sayanarijit/xplr |
| **zenta** | Meditative zen terminal screensaver | `zenta.sh — дзен-скринсейвер` | github.com/e6a5/zenta |
| **albafetch** | Faster neofetch alternative written in C | `albafetch` | github.com/alba4k/albafetch |
| **animfetch** | Animated system fetch pinned above your shell | `animfetch — анимированный fetch` | github.com/Andrew-Velox/animfetch |
| **archey4** | Arch Linux system information tool (maintained fork) | `archey` | github.com/HorlogeSkynet/archey4 |
| **bacon** | Фоновый компилятор/тестер Rust-проектов на лету | `bacon — фоновая проверка проекта` | github.com/Canop/bacon |
| **binsider** | Разбор ELF-бинарников в терминале | `binsider /usr/bin/ls — секции, символы, зависимости` | github.com/orhun/binsider |
| **bunnyfetch** | Tiny system info fetch utility | `bunnyfetch` | github.com/Rosettea/bunnyfetch |
| **CrabFetch** | Extremely fast and featureful command-line fetcher | `crabfetch` | github.com/LivacoNew/CrabFetch |
| **croc** | Передача файлов между машинами по кодовой фразе | `croc send файл — на второй машине croc <код>` | github.com/schollz/croc |
| **csvlens** | Просмотр CSV/TSV в терминале как в less | `csvlens data.csv — / поиск, q выход` | github.com/YS-L/csvlens |
| **ctop** | top для контейнеров (docker/podman) | `ctop — живой монитор контейнеров` | github.com/bcicen/ctop |
| **disfetch** | Yet another *nix distro fetching program, less complex | `disfetch` | github.com/q60/disfetch |
| **dua** | Анализ места на диске + интерактивное удаление | `dua i — интерактивный режим` | github.com/Byron/dua-cli |
| **dysk** | df для людей: диски человекочитаемо | `dysk — все точки монтирования` | github.com/Canop/dysk |
| **gdu** | Быстрый анализатор занятого места с TUI | `gdu /path — что съело диск` | github.com/dundee/gdu |
| **ghfetch** | Neofetch-like utility to fetch GitHub info in the terminal | `ghfetch <логин-github>` | github.com/SafarSoFar/ghfetch |
| **gitfetch** | GitHub contribution visualization tool inspired by neofetch | `gitfetch <логин-github>` | github.com/FabricSoul/gitfetch |
| **gitu** | Git-клиент в терминале в духе magit | `gitu — внутри git-репозитория` | github.com/altsem/gitu |
| **grex** | Генератор регулярок из примеров строк | `grex a1 b2 → '^a[12]b[12]$'` | github.com/pemistahl/grex |
| **halp** | Находит справку по незнакомой консольной утилите | `halp tar — соберёт --help, версию и страницу man` | github.com/orhun/halp |
| **jless** | Просмотрщик JSON с сворачиванием и поиском | `jless data.json — стрелки сворачивают узлы, / ищет` | github.com/PaulJuliusMartinez/jless |
| **jnv** | Интерактивный просмотр JSON с живым jq-фильтром | `jnv data.json — фильтр jq набирается вживую` | github.com/ynqa/jnv |
| **kmon** | Терминальный менеджер модулей ядра Linux | `kmon — список модулей, поиск и выгрузка` | github.com/orhun/kmon |
| **kondo** | Чистка build-артефактов проектов (node_modules/target) | `kondo ~/dev — найти мусор` | github.com/tbillington/kondo |
| **macchina** | System information fetcher with an emphasis on performance | `macchina — инфа о системе` | github.com/Macchina-CLI/macchina |
| **navi** | Интерактивные шпаргалки ( cheatsheets ) для командной строки | `navi widget bash\|zsh` | github.com/denisidoro/navi |
| **nb** | Заметки/закладки/блокноты — всё в CLI (один bash-файл) | `nb add текст заметки; nb ls` | github.com/xwmx/nb |
| **neofetch** | Command-line system information tool | `neofetch` | github.com/dylanaraps/neofetch |
| **nerdfetch** | POSIX nix fetch script using Nerdfonts | `nerdfetch (нужен Nerd Font)` | codeberg.org/thatonecalculator/NerdFetch |
| **onefetch** | Показывает инфо о git-репозитории ( committing, languages, lines... ) | `onefetch — из папки репозитория` | github.com/o2sh/onefetch |
| **pet** | Менеджер сниппетов: сохрани и вставь команду | `pet new / pet exec <имя>` | github.com/knqyf263/pet |
| **pokemon-icat** | Show any Pokemon sprite in your terminal | `pokemon-icat pikachu — спрайт покемона` | github.com/aflaag/pokemon-icat |
| **presenterm** | Терминальные презентации из markdown с темами | `presenterm slides.md` | github.com/mfontanini/presenterm |
| **pridefetch** | Neofetch, but gay | `pridefetch` | github.com/cartoon-raccoon/pridefetch |
| **rust-parallel** | Параллельный запуск команд, замена GNU parallel | `cat urls.txt \| rust-parallel -j4 curl -sO — четыре загрузки разом` | github.com/aaronriekenberg/rust-parallel |
| **rustscan** | Быстрый сканер портов с передачей результата в nmap | `rustscan -a 192.168.1.1 — порты, затем nmap по найденным` | github.com/bee-san/RustScan |
| **rxfetch** | Custom system fetching tool written in bash | `rxfetch` | github.com/mngshm/rxfetch |
| **slides** | Презентации прямо в терминале из markdown | `slides deck.md — презентация` | github.com/maaslalani/slides |
| **superfile** | Современный файловый менеджер в терминале | `spf — панели, превью, работа с файлами` | github.com/yorukot/superfile |
| **television** | Быстрый fuzzy-поиск по файлам, истории, git и процессам (tv) | `tv — общий fuzzy-искатель; tv files, tv env` | github.com/alexpasmantier/television |
| **ufetch** | Tiny system info for Unix-like operating systems | `ufetch` | gitlab.com/jschx/ufetch |
| **wtfutil** | Личный дашборд-терминал из модулей (ops-style) | `wtfutil — дашборд модулей` | github.com/wtfutil/wtf |
| **zk** | Zettelkasten-заметки в терминале | `zk new; zk list` | github.com/zk-org/zk |
| **bandwhich** | Какой процесс жрёт сеть — в реальном времени | `sudo bandwhich -i wlan0` | github.com/imsnif/bandwhich |
| **bottom** | Cross-platform graphical process/system monitor | `btm — монитор процессов с графиками` | github.com/ClementTsang/bottom |
| **broot** | Дерево каталогов с навигацией и предпросмотром | `broot — интерактивное дерево файлов` | github.com/Canop/broot |
| **csview** | Быстрый csv-просмотрщик с поддержкой CJK/эмодзи | — | github.com/wfxr/csview |
| **curlie** | The power of curl, the ease of use of httpie | `curlie https://api.github.com` | github.com/rs/curlie |
| **delta** | Подсветка синтаксиса для git diff/blame/grep, pager для df | `delta -- pager для git; git config core.pager delta` | github.com/dandavison/delta |
| **doggo** | Fast command-line DNS client for humans | `doggo example.com MX` | github.com/mr-karan/doggo |
| **fx** | Terminal JSON viewer and processor | `cat data.json \| fx — интерактивный JSON` | github.com/antonmedv/fx |
| **glow** | Рендер markdown прямо в терминале с подсветкой (charm) | `glow README.md — читай markdown в терминале` | github.com/charmbracelet/glow |
| **gping** | Ping, but with a graph | `gping 1.1.1.1 — ping с графиком` | github.com/orf/gping |
| **gum** | Glamorous tool для шелл-скриптов: спиннеры, выбор, ввод (charm-стиль) | `gum choose 'вариант 1' 'вариант 2'; gum spin -- sleep 2` | github.com/charmbracelet/gum |
| **hwatch** | watch с историей запусков и диффом вывода | `hwatch -n 2 df -h — стрелками листать историю, d показывает дифф` | github.com/blacknon/hwatch |
| **hyperfine** | Бенчмарк команд со статистикой и экспортом | `hyperfine 'sleep 0.3'` | github.com/sharkdp/hyperfine |
| **lazydocker** | Lazier way to manage everything docker | `запусти lazydocker при работающем docker` | github.com/jesseduffield/lazydocker |
| **lf** | Terminal file manager | `lf — файловый менеджер` | github.com/gokcehan/lf |
| **mise** | Менеджер рантаймов node/python/ruby — быстрый asdf-killer | `mise use --pin node@22` | github.com/jdx/mise |
| **monolith** | Сохраняет веб-страницу целиком в один HTML-файл | `monolith https://example.com -o page.html — страница со всеми ресурсами внутри` | github.com/Y2Z/monolith |
| **oha** | HTTP бенчмарк с красивым TUI | `oha -n 200 https://example.com` | github.com/hatoo/oha |
| **ripgrep** | Рекурсивный поиск по содержимому файлов, уважает .gitignore | `rg 'TODO' — поиск по проекту` | github.com/BurntSushi/ripgrep |
| **scc** | Счётчик строк кода по языкам — быстрее cloc | `scc ./project` | github.com/boyter/scc |
| **sd** | Intuitive find & replace CLI (sed alternative) | `sd 'старый текст' 'новый текст' file.txt` | github.com/chmln/sd |
| **sshs** | Терминальный выбор хоста из ~/.ssh/config | `sshs — список хостов, Enter подключает` | github.com/quantumsheep/sshs |
| **starship** | Minimal, blazing-fast, infinitely customizable cross-shell prompt | `eval "$(starship init bash)" — добавь в ~/.bashrc` | github.com/starship/starship |
| **tealdeer** | Быстрый tldr-client: примеры команд вместо man | `tldr tar — шпаргалки` | github.com/dbrgn/tealdeer |
| **throne** | Графический клиент прокси на Qt6 (sing-box и Xray) | — | github.com/throneproj/Throne |
| **trippy** | Гибрид mtr/traceroute с живым TUI | `sudo trip example.com` | github.com/fujiapple852/trippy |
| **viddy** | Modern watch command (with key bindings and diffs) | `viddy 'df -h' — watch с подсветкой diff` | github.com/sachaos/viddy |
| **watchexec** | Перезапуск команд при изменении файлов | `watchexec -- make test` | github.com/watchexec/watchexec |
| **xh** | Friendly and fast tool for sending HTTP requests | `xh GET https://api.github.com` | github.com/ducaale/xh |
| **yazi** | Blazing fast terminal file manager written in Rust | `yazi — файловый менеджер; выход Q` | github.com/sxyazi/yazi |
| **yj** | Конвертер YAML, TOML, JSON и HCL в обе стороны | `yj -yj < config.yaml — YAML в JSON` | github.com/sclevine/yj |

## Отключённые (по причинам)

- ~~bat~~ — В официальном репозитории Fedora уже есть актуальная версия (fedora44: bat 0.26.1; fedora44-upd: bat 0.26.1) — собственная сборка не нужна. Запись оставлена для паритета имён с parity-репозиторием.
- ~~catnap~~ — Компилятор nim отсутствует в Fedora 44; включить после установки choosenim
- ~~chezmoi~~ — В официальном репозитории Fedora уже есть актуальная версия (fedora44: chezmoi 2.70.0; fedora44-upd: chezmoi 2.73.0) — собственная сборка не нужна. Запись оставлена для паритета имён с parity-репозиторием.
- ~~diskonaut~~ — В Fedora пакет уже есть в основном репозитории (fedora44: diskonaut 0.11.0) — своя сборка не нужна. Запись оставлена для паритета имён с parity-репозиторием.
- ~~eDEX-UI~~ — Electron, огромная сборка; проще flathub
- ~~eza~~ — В официальном репозитории Fedora уже есть актуальная версия (fedora44: eza 0.23.4; fedora44-upd: eza 0.23.5) — собственная сборка не нужна. Запись оставлена для паритета имён с parity-репозиторием.
- ~~fd~~ — В официальном репозитории Fedora уже есть актуальная версия (fedora44: fd-find 10.4.2; fedora44-upd: fd-find 10.5.2) — собственная сборка не нужна. Запись оставлена для паритета имён с parity-репозиторием.
- ~~fzf~~ — В официальном репозитории Fedora уже есть актуальная версия (fedora44: fzf 0.67.0; fedora44-upd: fzf 0.75.0) — собственная сборка не нужна. Запись оставлена для паритета имён с parity-репозиторием.
- ~~Ghostty~~ — Требуется zig, которого нет в Fedora; собирать вручную или из COPR pgdev
- ~~gitui~~ — В официальном репозитории Fedora уже есть актуальная версия (fedora44: gitui 0.28.0; fedora44-upd: gitui 0.28.1) — собственная сборка не нужна. Запись оставлена для паритета имён с parity-репозиторием.
- ~~just~~ — В официальном репозитории Fedora уже есть актуальная версия (fedora44: just 1.47.1; fedora44-upd: just 1.59.0) — собственная сборка не нужна. Запись оставлена для паритета имён с parity-репозиторием.
- ~~k9s~~ — В официальном репозитории Fedora уже есть актуальная версия (fedora44: k9s 0.50.18; fedora44-upd: k9s 0.51.0) — собственная сборка не нужна. Запись оставлена для паритета имён с parity-репозиторием.
- ~~lazygit~~ — В официальном репозитории Fedora уже есть актуальная версия (fedora44-upd: lazygit 0.66.3) — собственная сборка не нужна. Запись оставлена для паритета имён с parity-репозиторием.
- ~~lnav~~ — В Fedora пакет уже есть в основном репозитории (fedora44: lnav 0.13.2) — своя сборка не нужна. Запись оставлена для паритета имён с parity-репозиторием.
- ~~nitch~~ — Компилятор nim отсутствует в Fedora 44; включить после установки choosenim
- ~~nyancat~~ — В официальном репозитории Fedora уже есть актуальная версия (fedora44: nyancat 1.5.2) — собственная сборка не нужна. Запись оставлена для паритета имён с parity-репозиторием.
- ~~termdvd~~ — Удалён из npm-registry (404); заменён пакетом dvd-term (alefnull/dvd-term)
- ~~tetris~~ — Апстрим на Haskell (Setup.hs) — в COPR не собрать без GHC
- ~~tokei~~ — В официальном репозитории Fedora уже есть актуальная версия (fedora44: tokei 14.0.0; fedora44-upd: tokei 15.0.0) — собственная сборка не нужна. Запись оставлена для паритета имён с parity-репозиторием.
- ~~weatherspect~~ — причина не указана
- ~~WezTerm~~ — Сборка ~40+ мин, может не собраться на s390x/ppc64le
- ~~winfetch~~ — Апстрим Windows-only ('Only supported on Windows'). На Linux используйте fastfetch/macchina

---

Всего пакетов: 173, отключено: 22.
