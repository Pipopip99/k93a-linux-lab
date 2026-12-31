# Linux на iPad2,4. Что подтверждено

Срез GitHub на **31 декабря 2026 г., UTC**. Предмет проверки — замена iOS на iPad2,4, Wi-Fi, A1395, 16 ГБ, iOS 9.3.5. Модель, объём и версия ОС заданы владельцем. **Тип NAND на этом экземпляре не проверен.** Загрузок и испытаний на планшете в рамках этой работы не было.

## Краткий вывод

Для работы с Linux сейчас наиболее обоснован путь с ядром на самом iPad и корневой файловой системой на компьютере через USB. Данные можно сохранять на компьютере. Для полной замены iOS нет проверенной цепочки от контроллера памяти до автономного запуска после выключения. Стирание iOS не устраняет ни одного из этих препятствий.

## 1. Как отличить платы

| Параметр | Целевая ревизия | Другая Wi-Fi ревизия | Родственный iPad mini |
|---|---|---|---|
| ProductType | `iPad2,4` | `iPad2,1` | `iPad2,5` |
| Плата | K93aAP | K93AP | P105AP |
| SoC | S5L8942X | S5L8940X | S5L8942X |
| CPID / BDID | `0x8942 / 0x06` | `0x8940 / 0x04` | `0x8942 / 0x0a` |
| Linux DTB | `s5l8942x-k93a.dtb` | `s5l8940x-k93.dtb` | `s5l8942x-p105.dtb` |

См. [дескриптор K93a](https://github.com/OrchardLinux/orchard/blob/f9caa5099469ef17d055673128cf7ab3a477e4e1/devices/k93a/device.toml#L8-L34), [дескриптор K93](https://github.com/OrchardLinux/orchard/blob/f9caa5099469ef17d055673128cf7ab3a477e4e1/devices/k93/device.toml#L8-L28), [сравнение трёх ADT](https://github.com/OrchardLinux/orchard/blob/f9caa5099469ef17d055673128cf7ab3a477e4e1/docs/bring-up/k93a.md#L69-L105) и [дерево P105](https://github.com/OrchardLinux/linux/blob/bc59d8bd70d7c45915b2dbb808e744bb31e0a77c/arch/arm/boot/dts/apple/s5l8942x-p105.dts#L15-L23). Маркировка A1395 встречается у обеих Wi-Fi ревизий. Надёжный признак — полный идентификатор платы вместе с ProductType. Совпадения одного CPID или объёма недостаточно.

## 2. Что проверено локально по коду

Проверены девять файлов в каждом из трёх сочетаний ревизий. Совпадение содержимого проверялось по Git blob ID. [Список входов](../evidence/lock.json) содержит полные SHA. Одинаковые файлы учитываются в каждом наборе. Для всех сравнений использовано одно и то же правило из `OrchardLinux/tools` на `483d8562`.

| Набор | orchard | linux | Результат |
|---|---|---|---|
| [Стабильный v0.4.6](https://github.com/OrchardLinux/orchard/releases/tag/v0.4.6) от 28 декабря | `25dac831` | `1e8484f0` | [Установка недоступна](../evidence/release.json) |
| [Ядро из upstream.lock](https://github.com/OrchardLinux/orchard/blob/f9caa5099469ef17d055673128cf7ab3a477e4e1/kernel/upstream.lock) | `f9caa509` | `16d52905` | [То же](../evidence/pin.json) |
| Главные ветки в момент проверки | `f9caa509` | `bc59d8bd` | [То же](../evidence/main.json) |

1. **Поддержка запуска.** В [device.toml](https://github.com/OrchardLinux/orchard/blob/f9caa5099469ef17d055673128cf7ab3a477e4e1/devices/k93a/device.toml#L30-L54) для K93a стоят `supported`, `storage_read = "missing"` и `storage_write = "missing"`. Отдельный признак `install` не задан. [Генератор матрицы](https://github.com/OrchardLinux/orchard/blob/f9caa5099469ef17d055673128cf7ab3a477e4e1/tools/catalog/generate#L504-L519) берёт в этом случае состояние записи. Поэтому строка [Installs в каталоге](https://github.com/OrchardLinux/orchard/blob/f9caa5099469ef17d055673128cf7ab3a477e4e1/docs/devices/k93a.md#L3-L12) согласуется с исходными данными.
2. **Доступ к устройству.** В [DTS платы](https://github.com/OrchardLinux/linux/blob/bc59d8bd70d7c45915b2dbb808e744bb31e0a77c/arch/arm/boot/dts/apple/s5l8942x-k93a.dts#L210-L219), [общем DTSI](https://github.com/OrchardLinux/linux/blob/bc59d8bd70d7c45915b2dbb808e744bb31e0a77c/arch/arm/boot/dts/apple/s5l8942x.dtsi) и [включении RTC](https://github.com/OrchardLinux/linux/blob/bc59d8bd70d7c45915b2dbb808e744bb31e0a77c/arch/arm/boot/dts/apple/apple-d1946-rtc.dtsi) проверены реальные объявления после исключения комментариев. Описания контроллера NAND не найдено. В качестве положительного контроля используется [узел P105](https://github.com/OrchardLinux/linux/blob/bc59d8bd70d7c45915b2dbb808e744bb31e0a77c/arch/arm/boot/dts/apple/s5l8942x-p105.dts#L126-L140). Тексты трёх файлов K93a совпадают во всех трёх версиях ядра. Статический анализ не исключает изменений загрузчиком и не доказывает физический тип микросхемы.
3. **Драйверы.** Общий [defconfig](https://github.com/OrchardLinux/linux/blob/bc59d8bd70d7c45915b2dbb808e744bb31e0a77c/arch/arm/configs/orchard_applearmv7_defconfig#L145-L184) включает H2FMI, SFTL и NBD. Это настройки ядра сразу для нескольких плат. В нём также есть [USB gadget и NCM](https://github.com/OrchardLinux/linux/blob/bc59d8bd70d7c45915b2dbb808e744bb31e0a77c/arch/arm/configs/orchard_applearmv7_defconfig#L606-L629), [ext4 и OverlayFS](https://github.com/OrchardLinux/linux/blob/bc59d8bd70d7c45915b2dbb808e744bb31e0a77c/arch/arm/configs/orchard_applearmv7_defconfig#L782-L786). Наличие драйвера само по себе не создаёт устройство для K93a. Это проверка исходной конфигурации, без компиляции.
4. **Замена всей ОС.** В [whole_ipad()](https://github.com/OrchardLinux/tools/blob/483d8562fbc8d4ed88f15bc8f47257e708bd3952/crates/flow/src/rules.rs#L279-L288) режим использования всего диска исключён для 32-битных плат. [Происхождение правила и лицензия GPL-2.0-or-later](../NOTICE.md#orchard-installer-rule) проверены по исходнику и манифестам. Утилита сверяет ревизию и SHA-256 всего файла с результатом ручного анализа. [Документация об удалении iPadOS](https://github.com/OrchardLinux/tools/blob/483d8562fbc8d4ed88f15bc8f47257e708bd3952/docs/install.md#L162-L171) прямо исключает 32-битные платы. [Обычный путь ARM32](https://github.com/OrchardLinux/tools/blob/483d8562fbc8d4ed88f15bc8f47257e708bd3952/docs/install.md#L340-L372) рассчитан на свободное пространство LwVM или ранее выделенный Linux-раздел, включая 512 МиБ под загрузку. Свободные гигабайты файловой системы iOS и нераспределённые диапазоны LwVM — разные величины. Фактическая разметка этого iPad неизвестна.

## 3. Что показали разработчики на других iPad2,4

Описанный далее USB-NBD относится к [внешней работе olekkut](../NOTICE.md#external-usb-nbd-project). Реализация в этот репозиторий не включена.

- [Orchard PR #831](https://github.com/OrchardLinux/orchard/pull/831) и [PR ядра #443](https://github.com/OrchardLinux/linux/pull/443) приняты 14 декабря. Автор запустил Linux 6.12 и графический Omarchy A на физическом K93a через USB-NBD. Сообщены работоспособные экран, аппаратная графика, сенсор, питание и камеры. [Подробный отчёт того же автора](https://github.com/olekkut/ipad2-k93a-orchard-linux/blob/2263712cfc6bf2e2e1c05ed80b4e4e7fb5e44aad/README.md#L1-L28) показывает режим с сохранением изменённых блоков на хосте. Это один источник аппаратных результатов, даже если он опубликован в нескольких местах.
- [Отчёт от 26 декабря](https://github.com/OrchardLinux/orchard/issues/1017#issuecomment-8082503076) подтверждает запуск проверки оборудования из RAM на Linux 7.4 с изменённой iOS 8.4.1. Для того теста понадобилась локальная правка рецепта. [Исправление #1068](https://github.com/OrchardLinux/orchard/pull/1068) вошло 27 декабря, оно относится к подготовке файлов периферии. Исправление не добавляет NAND. Тест 7.4 не охватывал весь рабочий стол.
- [Матрица](https://github.com/OrchardLinux/orchard/blob/f9caa5099469ef17d055673128cf7ab3a477e4e1/docs/devices/k93a.md#L27-L43) осторожнее отчёта автора по Wi-Fi и звуку. Сканирование сетей и регистрацию аудиокарты нельзя считать гарантией устойчивого соединения и воспроизведения на любой сборке. Сон при USB-NBD блокировался. Роль USB-хоста для внешнего диска на K93a остаётся без испытаний. Оперативной памяти всего 512 МБ.
- [Текущая платформа](https://github.com/OrchardLinux/orchard/blob/f9caa5099469ef17d055673128cf7ab3a477e4e1/platforms/apple-armv7.toml) ориентирована на Linux 7.4 в `main`. [Переход с 6.12](https://github.com/OrchardLinux/orchard/pull/1024) важен при подборе ядра, DTB, модулей и initramfs. Старые инструкции и новые бинарные компоненты нельзя считать взаимозаменяемыми без проверки.

### Что значит iOS 9.3.5

В [описании платы](https://github.com/OrchardLinux/orchard/blob/f9caa5099469ef17d055673128cf7ab3a477e4e1/devices/k93a/README.md#L80-L89) iOS 9.3.5 соответствует сборке 13G36. Orchard использует компоненты образа 8.4.1 (12H321). Версия исходного образа для получения компонентов и установленная ОС — разные параметры. Доказательств необходимости немедленно откатывать именно этот экземпляр нет.

[Доступные варианты входа](https://github.com/OrchardLinux/orchard/blob/f9caa5099469ef17d055673128cf7ab3a477e4e1/docs/devices/k93a.md#L48-L55) и [документация инструментов](https://github.com/OrchardLinux/tools/blob/483d8562fbc8d4ed88f15bc8f47257e708bd3952/docs/run.md#L54-L77) описывают аппаратный вход с Pico и программный kDFU из модифицированной iOS. Подтверждённый отчёт выше относится ко второму варианту с 8.4.1. Загрузка с неизменённой 9.3.5 по одному обычному кабелю не установлена. Вариант с внешним оборудованием требует отдельной проверки для данной комбинации. Переход на другую iOS, модификация системы и установка утилит не выполнялись.

## 4. Почему вывод о NAND пока открыт

**Версия Orchard.** [Отчёт о первичном запуске](https://github.com/OrchardLinux/orchard/blob/f9caa5099469ef17d055673128cf7ab3a477e4e1/docs/bring-up/k93a.md#L197-L212) ссылается на статическое Apple DeviceTree из 12H321. У узла `/arm-io/flash-controller0/disk` значение `bfn-max-major-version` равно нулю, `bfn-enable-pool-format` отсутствует, `ppn-device` равен нулю до заполнения загрузчиком. Из этого авторы предполагают raw MLC, аппаратную коррекцию BCH и слои VSVFL/YAFTL. На первом запуске [не появилось устройств NAND](https://github.com/OrchardLinux/orchard/blob/f9caa5099469ef17d055673128cf7ab3a477e4e1/docs/bring-up/k93a.md#L65-L67). При намеренно пропущенном узле это ожидаемо для разных типов чипа.

**Другая улика для K93a.** В [Project Cascadia #43](https://github.com/rzxvx/Project-Cascadia/issues/43) автор порта `iPad2,4` [сообщает о PPN](https://github.com/rzxvx/Project-Cascadia/issues/43#issuecomment-6978483291). В [опубликованном фрагменте лога](https://github.com/rzxvx/Project-Cascadia/issues/43#issuecomment-7268809060) распознан профиль `030800P` с геометрией `2088 × 128`, затем не найден пригодный контекст VFL и монтирование завершилось с `-5`. [Код Cascadia](https://github.com/rzxvx/Project-Cascadia/blob/b2f8658411c838b1bffae8cd6cda1a2609add269/devices/a5/patches/files/drivers/mtd/nand/apple/sftl_mount.c#L35-L81) присваивает имя профиля по размерам. Эта строка сама по себе не удостоверяет маркировку чипа. Автор также [вспоминает название AppleSwissPPNFTL](https://github.com/rzxvx/Project-Cascadia/issues/43#issuecomment-7268783010), без опубликованного в этом сообщении дерева работающего устройства.

**Статус на дату проверки.** [30 декабря автор сообщил о намерении проверить #138](https://github.com/rzxvx/Project-Cascadia/issues/43#issuecomment-8209973031). На момент проверки [PR #138](https://github.com/rzxvx/Project-Cascadia/pull/138) открыт, описанная автором проверка выполнена на iPad mini A1432. [PR #52](https://github.com/rzxvx/Project-Cascadia/pull/52) тоже относится к mini. Подтверждения успешного чтения логического диска K93a в этой ветке обсуждения нет.

**Вывод.** Статический ADT не позволяет закрыть вопрос о конкретном чипе. Отчёт о другом K93a даёт повод проверять и PPN. Он не доказывает распространённость вариантов или даже наличие двух вариантов у K93a. MLC описывает ячейки памяти, PPN — интерфейс пакета. Здесь важно различить прямое управление NAND с BCH и доступ через PPN, а затем отдельно идентифицировать формат трансляции логических блоков.

## 5. Что можно переиспользовать

| Источник | Полезный результат | Ограничение |
|---|---|---|
| [Motur-cmd/cascadia-k93](https://github.com/Motur-cmd/cascadia-k93/blob/4db53020ed2cab4f211de004908f98d80111decc/README.md#L1-L23) | На одном K93 используется MTD → UBI → UBIFS | Это `iPad2,1`. В [описании загрузки](https://github.com/Motur-cmd/cascadia-k93/blob/4db53020ed2cab4f211de004908f98d80111decc/README.md#L82-L94) для повторного старта требуются Pico и компьютер. Работа без кабеля после старта не означает автономный холодный старт. |
| [Orchard Linux #428](https://github.com/OrchardLinux/linux/pull/428) | Предложен отдельный путь только чтения для raw MLC, VSVFL и YAFTL | Открытый PR для K93AP, S5L8940X. [Отчёт о повторном чтении](https://github.com/OrchardLinux/linux/pull/428#issuecomment-7675144479) не относится к K93a. |
| [Общая SFTL Orchard](https://github.com/OrchardLinux/linux/blob/bc59d8bd70d7c45915b2dbb808e744bb31e0a77c/drivers/mtd/apple-sftl-core.c#L527-L549) | В ядре есть профиль N41 на 16 ГБ с 2088 блоками, 128 страницами и двумя CAU на шину | Это измерения iPhone 5. [Выбор геометрии](https://github.com/OrchardLinux/linux/blob/bc59d8bd70d7c45915b2dbb808e744bb31e0a77c/drivers/mtd/apple-sftl-core.c#L3176-L3191) требует также числа шин, CAU и размера страницы. Два совпавших числа не квалифицируют плату. |
| [Пример на K93](https://github.com/OrchardLinux/linux/blob/bc59d8bd70d7c45915b2dbb808e744bb31e0a77c/arch/arm/boot/dts/apple/s5l8940x-k93.dts#L28-L35) | Для одной модели описаны разные реализации памяти | Это аргумент проверять каждый образец, без переноса результата на другую ревизию. |

Важное ограничение для разработчиков. [Функция разрешения записи H2FMI](https://github.com/OrchardLinux/linux/blob/bc59d8bd70d7c45915b2dbb808e744bb31e0a77c/drivers/mtd/devices/mtd-apple-h2fmi.h#L128-L141) включает сочетание `2 CAU / 2088 блоков`. [Драйвер](https://github.com/OrchardLinux/linux/blob/bc59d8bd70d7c45915b2dbb808e744bb31e0a77c/drivers/mtd/devices/mtd-apple-h2fmi.c#L3236-L3253) учитывает дополнительные условия. Фактическая запись на K93a не проверена. Нельзя подставлять узел P105 и полагаться на монтирование `ro`. Монтирование не исключает действий драйвера при инициализации. Для первого эксперимента с накопителем нужна отдельная сборка, в которой недоступны сами операции изменения носителя.

## 6. Локальный эксперимент с VFL

[Исходный код Cascadia](https://github.com/rzxvx/Project-Cascadia/blob/b2f8658411c838b1bffae8cd6cda1a2609add269/devices/a5/patches/files/drivers/mtd/nand/apple/sftl_mount.c#L197-L310) использует позицию записи в журнале. [Изменения #138](https://github.com/rzxvx/Project-Cascadia/pull/138/files) интерпретируют указатель как номер блока A/B и страницу, затем сверяют секцию и порядок записей. [Модель](../k93a/vfl.py) проверяет только эту разницу для четырёх таблиц и 64 страниц SLC. Входные данные придуманы, содержимого NAND нет.

| Сценарий | По индексу последовательности | По закодированному адресу |
|---|---|---|
| Обычный блок B | Принят | Принят |
| Переход журнала в A, тестовые страницы 2, 6, 9 и 15 | Отклонён | Принят |
| Нет записи, ошибка секции, нарушен порядок, лишний разряд или выход за границу | Отклонены все пять | Отклонены все пять |

[Результат в JSON](../evidence/vfl-synthetic.json) показывает возможный механизм сбоя. Реальный журнал K93a не анализировался. Этот эксперимент не воспроизводит весь драйвер, не устанавливает причину `-5` и ничего не доказывает о NAND конкретного iPad.

[Дальнейшая работа и критерии остановки](NEXT.ru.md) · [Как повторить проверки](REPRODUCE.md)
