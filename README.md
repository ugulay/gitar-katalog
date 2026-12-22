# Gitar kataloğu

[Gitar Öğretmeni](https://github.com/ugulay) uygulamasının açık parça kataloğu. Uygulama listeyi buradan okur, seçilen parçayı buradan indirir. *English below.*

## Parça gönder

En kolayı [formu doldurmak](https://github.com/ugulay/gitar-katalog/issues/new?template=parca.yml). GitHub biliyorsan `pieces/` klasörüne bir dosya ekleyip pull request aç. Her parça yayımlanmadan önce okunur.

Yalnız şunları gönder:

- kendi besteni ya da
- telifsiz bir ezginin kendi düzenlemeni.

Bilinen şarkıların TAB'ları, kendin çıkarmış olsan bile, bestecinin izni olmadan yayımlanamaz. Hakkın olan bir parçayı burada görürsen [bize yaz](https://github.com/ugulay/gitar-katalog/issues/new), kaldırırız.

## Parça nasıl yazılır?

Dosyanın adı `id` ile aynıdır, örneğin `pieces/ilk_kivilcim.toml`:

```toml
[chords]                     # 6. telden 1. tele; x çalınmaz
Em = "0 2 2 0 0 0"

[[tune]]
id = "ilk_kivilcim"          # a-z, 0-9 ve _
title = "İlk Kıvılcım"
composer = ""                # halk ezgisinde boş
by = "adın"
genre = "rock"               # rock metal blues jazz funk pop country folk classical children holiday
level = 1                    # 1 kolay, 2 orta, 3 zor
bpm = 96
beats = 4                    # ölçüdeki vuruş: 3 ya da 4
form = "A:soft A:groove Z:end"   # bölümlerin sırası ve grubun gücü: soft, groove, full, end
[tune.parts.A]
band = "Em | G"              # her ölçü için akor; yalnız davul için -
play = "E2*2 6.0+5.2*2 | G2 A2 B2*1.5 -*.5"
[tune.parts.Z]
band = "Em"
play = "Em*4"
```

`play` içinde `|` ölçüleri ayırır. `E2` ilk perdelerde çalınan bir nota, `6.3` altıncı telin üçüncü perdesi, `6.0+5.2` birlikte çalınan iki tel, `Em` tablodaki akor, `-` sus, `_` öncekinin çınlamasıdır. Hepsi bir vuruş sürer; `*2` iki, `*.5` yarım vuruş yapar.

Denetlemek için: `python3 check.py`. `index.json` kendiliğinden güncellenir, elle değiştirme.

## Lisans

Kullanıcıların gönderdiği parçalar [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.tr) ile yayımlanır. `by` satırı boş olan ya da `Gitar Öğretmeni` yazan parçaların düzenlemeleri uygulamanındır; çalmak ve indirmek serbesttir, başka kullanım için sor. Ezgiler telifsiz ya da gönderenin kendi bestesidir. `source` satırı ezginin alındığı eski kitabı söyler.

---

# Guitar catalogue

The public catalogue of the Gitar Öğretmeni app, which reads the list and downloads the pieces from here.

**To send a piece**, [fill in the form](https://github.com/ugulay/gitar-katalog/issues/new?template=parca.yml), or add a file to `pieces/` and open a pull request. Every piece is read before it is published. Send only your own music, or your own arrangement of a melody in the public domain. Tabs of known songs cannot be published without permission, even if you worked them out yourself. If you find a piece here that is yours, [tell us](https://github.com/ugulay/gitar-katalog/issues/new) and we remove it.

**The form of a piece** is shown in the example above. `band` has a chord for each bar, or `-` for only drums. In `play`, `|` separates bars, `E2` is a note on the first frets, `6.3` is the 6th string at the 3rd fret, `6.0+5.2` is two strings together, `Em` is a chord from the table, `-` is a rest and `_` lets the last note ring. Everything lasts one beat, or as many as stand behind a `*`. Check it with `python3 check.py`; `index.json` is written automatically.

Pieces sent by players are published under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The arrangements of pieces whose `by` is empty or `Gitar Öğretmeni` belong to the app: play and download them freely, and ask for any other use. The melodies are in the public domain or by those who sent them.
