# Совместная работа через GitHub (инструкция на русском)

Инструкция рассчитана на команду из пяти человек и обычный GitHub-репозиторий. Создатель репозитория становится владельцем. В личном репозитории добавленные участники получают права collaborator с возможностью читать и отправлять изменения; это означает, что каждому нужно доверять. При работе с организацией права настраиваются отдельно.

## 1. Открыть созданный репозиторий

Ваш репозиторий уже создан: [UDJEN1488/Project_Z](https://github.com/UDJEN1488/Project_Z). Используйте его вместо создания нового. HTTPS-адрес для команд Git:

```text
https://github.com/UDJEN1488/Project_Z.git
```

Если проект на GitHub пока пустой, можно отправить стартовый проект по шагам ниже. Если в репозитории уже есть важные файлы или commits, сначала клонируйте его и распакуйте файлы проекта в эту рабочую копию — не выполняйте `git init` поверх неё и не перезаписывайте существующий `README`/историю.

## 2. Добавить четырёх участников

Владельцу репозитория:

1. Откройте страницу репозитория → **Settings** → **Collaborators** (иногда раздел называется **Collaborators and teams**).
2. Нажмите **Add people**.
3. Введите GitHub-логин или адрес участника, выберите нужную учётную запись и отправьте приглашение.
4. Каждый участник должен принять приглашение из уведомлений GitHub или письма.
5. Проверьте, что все четыре человека появились в списке доступа.

Не делитесь паролем владельца или токеном доступа. Если репозиторий создан в организации, попросите владельца организации выдать минимально нужные права на репозиторий.

## 3. Владелец загружает стартовый проект

Если вы распаковали архив и получили вложенную папку `satellite-sgp4-part1`, а Git инициализировали в родительской папке `ЦП`, сначала перенесите содержимое проекта в корень репозитория. Откройте PowerShell в `C:\\Users\\HONOR\\Desktop\\ЦП` и выполните:

```powershell
Get-ChildItem .\\satellite-sgp4-part1 -Force | Where-Object { $_.Name -ne ".git" } | ForEach-Object { Copy-Item -LiteralPath $_.FullName -Destination . -Recurse -Force }
git status
```

Убедитесь, что в `git status` появились файлы проекта, в том числе `.github`, `src`, `tests`, `README.md` и `pyproject.toml`. Не запускайте `git init` повторно и не переходите во вложенную папку, чтобы создавать там отдельный репозиторий. После проверки выполните commit и push командами ниже.

Если `Project_Z` **пустой** и файлы проекта ещё не находятся в нём, распакуйте ZIP в отдельную папку. Откройте PowerShell в корневой папке проекта и выполните:

```powershell
git init -b main
git add .
git commit -m "Initial SGP4 part 1 implementation"
git remote add origin https://github.com/UDJEN1488/Project_Z.git
git push -u origin main
```

Если репозиторий уже инициализирован на GitHub (например, там есть README), безопаснее сначала клонировать его, затем скопировать файлы проекта внутрь клонированной папки и сделать обычный commit:

```powershell
git clone https://github.com/UDJEN1488/Project_Z.git
cd Project_Z
# Скопируйте файлы проекта в эту папку, не затирая существующие нужные файлы
git status
git add .
git commit -m "Add SGP4 part 1 project"
git push -u origin main
```

Если Git ранее сообщил, что не знает автора commit, сначала настройте имя и email в разделе 9 ниже. При запросе GitHub авторизуйтесь через браузер или Credential Manager; пароль аккаунта в Git вводить не нужно.

Убедиться, что удалённый репозиторий подключён:

```powershell
git remote -v
git branch --show-current
```

## 4. Как каждому сделать свою ветку

Предложение для пяти человек: одна основная ветка `main` и по одной рабочей ветке для каждого участника. Владелец и четверо приглашённых — всего пять рабочих веток. Имена лучше делать понятными, например:

```text
feature/sgp4-core
feature/tle-validation
feature/time-grid
feature/json-output
feature/tests-docs
```

Это примеры, а не обязательная привязка ролей. Каждый выбирает отдельную ветку и сообщает её название команде. Ветка создаётся **из актуальной `main`**, не из чужой рабочей ветки.

В GitHub через сайт:

1. Откройте репозиторий и выберите список веток (обычно кнопка с текущей веткой `main`).
2. Введите уникальное имя, например `feature/tle-validation`.
3. Нажмите пункт **Create branch: feature/tle-validation from 'main'**.

Или через PowerShell после `git clone`:

```powershell
git switch main
git pull --ff-only origin main
git switch -c feature/tle-validation
git push -u origin feature/tle-validation
```

Каждый участник подставляет своё имя ветки, например `feature/json-output`. Владелец может создать все пять веток через веб-интерфейс, но обычно удобнее, чтобы участники создали свои после принятия приглашения.

## 5. Клонировать проект и работать в своей ветке

Если участник ещё не скачал проект:

```powershell
git clone https://github.com/UDJEN1488/Project_Z.git
cd Project_Z
git switch -c feature/MY-TASK
git push -u origin feature/MY-TASK
```

Если ветка уже создана на GitHub, вместо `git switch -c` выполните:

```powershell
git fetch origin
git switch --track origin/feature/MY-TASK
```

Перед началом работы каждый раз проверьте текущую ветку:

```powershell
git branch --show-current
```

Сделайте маленькое изменение, запустите тесты, затем сохраните его:

```powershell
python -m unittest discover -s tests -v
git add src tests README.md
git commit -m "Describe the change"
git push
```

Добавляйте в commit только файлы своей задачи. Не коммитьте `.venv`, пароли, токены, временные результаты или чужую незавершённую работу.

## 6. Pull request вместо прямого изменения main

1. Откройте репозиторий → **Compare & pull request** либо вкладку **Pull requests** → **New pull request**.
2. Выберите `base: main` и `compare: feature/MY-TASK`.
3. В заголовке напишите суть изменения. В описании укажите: что сделано, как проверено, какие файлы затронуты.
4. Назначьте одного другого участника проверяющим (reviewer). Не проверяйте только собственный PR.
5. После замечаний исправьте код в той же ветке, снова сделайте commit и `git push`; PR обновится.
6. После одобрения и успешных проверок слейте PR в `main`. Если команда не уверена — пусть сливает владелец репозитория.

Сначала договоритесь, кто и когда нажимает **Merge**. Не включайте обязательную защиту ветки `main`, если ваша GitHub-конфигурация не позволяет выполнить merge одному участнику; правила защиты веток зависят от типа репозитория и доступного плана.

## 7. Обновить свою ветку после изменений в main

После чужого принятого PR:

```powershell
git switch main
git pull --ff-only origin main
git switch feature/MY-TASK
git merge main
git push
```

Если возник конфликт, не выбирайте наугад: откройте отмеченные файлы, вместе решите, какой вариант нужен, удалите маркеры `<<<<<<<`, `=======`, `>>>>>>>`, запустите тесты и сделайте commit. Если вы не уверены — остановитесь и попросите участника помочь.

## 8. Командные договорённости именно для этого проекта

- Перед интеграцией согласуйте контракт JSON: UTC-формат времени, `position_km: [x,y,z]`, `velocity_km_s: [vx,vy,vz]`, `reference_frame: TEME`.
- **Не** интерпретируйте TEME как широту/долготу и не отображайте непосредственно на вращающемся глобусе. Преобразование к земной системе — отдельная последующая задача.
- Не редактируйте один файл параллельно в двух ветках без договорённости. Уведомляйте команду, если меняете общий формат данных.
- Перед pull request выполните установку проекта и тесты из README.
- Назначьте владельца на время семестра, который принимает PR и следит за `main`; это организационная роль, не лишающая остальных права предлагать изменения.

## 9. Типичные команды Git

```powershell
git status                         # какие файлы изменены
git branch --show-current          # активная ветка
git switch feature/MY-TASK         # перейти на существующую ветку
git add путь\к\файлу               # подготовить файл к commit
git commit -m "Краткое описание"   # сохранить изменение локально
git push                           # отправить свою ветку на GitHub
git fetch origin                   # получить сведения о новых ветках/commit
```

Если Git просит задать имя и email для автора commit, настройте их в PowerShell. Для вашего аккаунта используйте GitHub-логин `UDJEN1488` и предоставленный `noreply`-адрес:

```powershell
git config --global user.name "UDJEN1488"
git config --global user.email "336225675+UDJEN1488@users.noreply.github.com"
```

Эта настройка применяется ко всем репозиториям на вашем компьютере. Проверить её можно так:

```powershell
git config --global user.name
git config --global user.email
```

Если нужно настроить имя и email только для текущего проекта, перейдите в папку репозитория и выполните команды без `--global`:

```powershell
git config user.name "UDJEN1488"
git config user.email "336225675+UDJEN1488@users.noreply.github.com"
```

После настройки повторите `git commit`.

## Короткий сценарий участника

```powershell
git clone https://github.com/UDJEN1488/Project_Z.git
cd Project_Z
git switch -c feature/MY-TASK
# изменить свои файлы
python -m unittest discover -s tests -v
git add .
git commit -m "Describe the change"
git push -u origin feature/MY-TASK
```

Затем открыть на GitHub pull request из своей ветки в `main` и дождаться review.
