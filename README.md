# VIDI · NurseryPool SOLO

HiveOS için bağımsız bağlantı paketi. Yalnızca yerel NurseryPool Linux 1.2.3 kiti ve Aria Energy VIDI 1.0.6 ile kullanılmak üzere hazırlandı. Canlı kazım testi bekleniyor.

## Kurulum

Önce [NurseryPool](https://vidi.nurserypool.com/) üyeliğiyle resmi kiti HiveOS üzerinde user hesabında /home/user/nurserypool/vidi-mineur dizinine kurun. Jetonu yalnızca kitin yerel istemine girin. Python 3.10, screen, jq, setpriv, NVIDIA sürücüsü ve model için en az 11 GB boş alan gerekir.

| HiveOS alanı | Değer |
|---|---|
| Coin | VIDI |
| Pool | Configure in miner |
| Miner | Custom |
| Miner name | npvidi |
| Installation URL | https://github.com/wolki721/vidi-hiveos/releases/download/v1.0.1/npvidi-1.0.1.tar.gz |
| Wallet and worker template | SOLO |
| Pool URL | 162.19.84.16:9232 |

Şifre, ek parametre ve algoritma alanlarını boş bırakın. **HiveOS cüzdan seçimi yalnızca etikettir.** Kit her kart için ayrı anahtar üretir ve açık adresi NurseryPool'a kaydeder. Ödüller için kitin cles dizinini güvenli biçimde yedekleyin. Anahtar ve jetonları GitHub'a yüklemeyin.

## Çalışma

Profili seçmek mevcut kazımı durdurur. Geçişten önce user hesabında python3 -I solo.py --check ile kontrol edin. Başlangıçta havuz ile ağ arasında 10 bloktan fazla fark varsa veya ağ verisi 10 dakikadan eskiyse bağlantı paketi kendi güvenlik önlemi olarak durur. HiveOS önceki profile otomatik dönmez.

İlk çalıştırma madenciyi ve modeli indirir, kitin doğrulamasını ve kart testlerini çalıştırır. Bu süreç zaman alabilir. Hızlar units/s olarak HiveOS hız alanına yazılır. Pay sayaçları desteklenmez. Ayrıntılar kitin run/gN/hive-solo.log dosyalarındadır. Bu paket otomatik sürüm güncellemez.
