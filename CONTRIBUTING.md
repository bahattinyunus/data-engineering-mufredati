# 🤝 Katkıda Bulunma Rehberi

**Data Engineering Müfredatı**, Türkçe teknik literatüre temel prensiplerden (First-Principles) ileri düzey Post-AI mimarilerine kadar uzanan, açık kaynaklı ve yüksek kaliteli bir mühendislik kaynağı kazandırmayı hedefler.

## Nasıl Katkıda Bulunabilirsiniz?

1. **İçerik Geliştirme:** Mevcut modüllere derinlikli açıklamalar, gerçek dünya vaka analizleri (case studies) veya Mermaid mimari diyagramları ekleyebilirsiniz.
2. **Laboratuvar Senaryoları (`labs/`):** Yeni uygulamalı projeler ekleyebilir veya mevcut laboratuvarları farklı dillerde (Rust, Go, C++, Scala) genişletebilirsiniz.
3. **Hata ve Yazım Düzeltmeleri:** Teknik hataları, bozuk bağlantıları veya anlatım bozukluklarını düzeltebilirsiniz.
4. **Sorular ve Tartışmalar:** Eksik gördüğünüz konuları GitHub Issues üzerinden önerebilirsiniz.

## Katkı Süreci

1. Depoyu fork'layın ve yeni bir dal (branch) oluşturun:
   ```bash
   git checkout -b feat/modul-eklemesi
   ```
2. Değişikliklerinizi yapın. Kod içeren laboratuvarlarda testlerin geçtiğinden emin olun.
3. Anlamlı commit mesajları kullanın ([Conventional Commits](https://www.conventionalcommits.org/) önerilir):
   - `docs(modul-01): LSM-Tree compaction diyagramı eklendi`
   - `feat(lab-01): Bloom filter optimizasyonu eklendi`
   - `fix(readme): kırık modül bağlantıları düzeltildi`
4. Değişikliklerinizi push'layın ve açıklayıcı bir **Pull Request** açın.

## Yazım İlkeleri

- **Araç Odaklı Değil, Prensip Odaklı Olun:** "X aracında şu butona basın" yerine "X aracı bu problemi bellek/disk/ağ düzeyinde nasıl çözer?" sorusunu yanıtlayın.
- **Teknik Terimlerde Tutarlılık:** Türkçe karşılığı yerleşmemiş teknik terimlerde İngilizce aslı parantez içinde veya doğrudan kullanılabilir (örn. *Eşgüçlülük (Idempotency)*, *Write-Ahead Log (WAL)*).
- **Görselleştirme:** Karmaşık veri akışlarını metinle boğmak yerine `mermaid` diyagramları ile destekleyin.
