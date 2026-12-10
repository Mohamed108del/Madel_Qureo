import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:image_picker/image_picker.dart';
import 'package:url_launcher/url_launcher.dart';
import '../../core/config/app_config.dart';
import '../../core/l10n/app_strings.dart';
import '../../data/models/models.dart';
import '../../state/app_controller.dart';
import '../widgets/badges.dart';

class StoreScreen extends StatefulWidget {
  final AppController controller;
  final AppStrings s;

  const StoreScreen({super.key, required this.controller, required this.s});

  @override
  State<StoreScreen> createState() => _StoreScreenState();
}

class _StoreScreenState extends State<StoreScreen> {
  final _codeCtrl = TextEditingController();
  final Set<String> _pickedCustom = {};
  bool _redeeming = false;

  @override
  void dispose() {
    _codeCtrl.dispose();
    super.dispose();
  }

  Future<void> _redeem() async {
    if (_codeCtrl.text.trim().isEmpty) return;
    setState(() => _redeeming = true);
    try {
      final titles = await widget.controller.redeemCode(_codeCtrl.text);
      _codeCtrl.clear();
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('✓ $titles')));
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.toString())));
      }
    } finally {
      if (mounted) setState(() => _redeeming = false);
    }
  }

  void _openPaySheet(String title, int amount, List<String> itemIds, {String? bundleId}) {
    final phoneCtrl = TextEditingController();
    String? imgBase64;
    String imgName = 'receipt.jpg';
    bool sending = false;

    showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setModalState) => Padding(
          padding: EdgeInsets.only(
            left: 18,
            right: 18,
            top: 18,
            bottom: MediaQuery.of(ctx).viewInsets.bottom + 20,
          ),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text(title, style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w900)),
              const SizedBox(height: 6),
              Text(
                'Vodafone Cash: ${AppConfig.vodafoneCashNumber}  •  $amount EGP',
                style: TextStyle(color: Theme.of(ctx).colorScheme.secondary, fontWeight: FontWeight.w800),
              ),
              const SizedBox(height: 12),
              TextField(
                controller: phoneCtrl,
                keyboardType: TextInputType.phone,
                decoration: const InputDecoration(labelText: 'الرقم المحوّل منه'),
              ),
              const SizedBox(height: 10),
              OutlinedButton.icon(
                onPressed: () async {
                  final x = await ImagePicker().pickImage(source: ImageSource.gallery, imageQuality: 80);
                  if (x != null) {
                    final bytes = await x.readAsBytes();
                    setModalState(() {
                      imgName = x.name;
                      imgBase64 = base64Encode(bytes);
                    });
                  }
                },
                icon: Icon(imgBase64 == null ? Icons.upload_rounded : Icons.check_circle_rounded),
                label: Text(imgBase64 == null ? 'رفع صورة الإيصال (سكرين شوت)' : 'تم اختيار: $imgName'),
              ),
              const SizedBox(height: 14),
              FilledButton(
                onPressed: sending
                    ? null
                    : () async {
                        if (phoneCtrl.text.trim().length < 10 || imgBase64 == null) return;
                        setModalState(() => sending = true);
                        try {
                          final orderId = await widget.controller.submitOrder(
                            senderPhone: phoneCtrl.text,
                            packageTitle: title,
                            itemIds: itemIds,
                            bundleId: bundleId,
                            screenshotBase64: imgBase64!,
                            screenshotName: imgName,
                          );
                          if (ctx.mounted) Navigator.pop(ctx);
                          if (mounted) {
                            ScaffoldMessenger.of(context).showSnackBar(
                              SnackBar(content: Text('تم إرسال الطلب #$orderId للمراجعة والتفعيل التلقائي ✓')),
                            );
                          }
                        } catch (e) {
                          setModalState(() => sending = false);
                          if (mounted) {
                            ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.toString())));
                          }
                        }
                      },
                child: Text(sending ? 'جاري الإرسال…' : 'إرسال إثبات الدفع'),
              ),
            ],
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final c = widget.controller;
    final acc = c.account;
    final quote = CustomQuote.compute(c.storeItems, _pickedCustom);

    return RefreshIndicator(
      onRefresh: () => Future.wait([c.refreshStore(), c.refreshOrders()]),
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Row(
                children: [
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(widget.s.accountCode, style: const TextStyle(fontSize: 12)),
                        Text(acc?.code ?? 'M.Adel------', style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w900)),
                      ],
                    ),
                  ),
                  IconButton(
                    icon: const Icon(Icons.copy_rounded),
                    onPressed: () {
                      if (acc != null) Clipboard.setData(ClipboardData(text: acc.code));
                    },
                  ),
                  Chip(label: Text('◆ ${acc?.diamonds ?? 5}')),
                ],
              ),
            ),
          ),
          const SizedBox(height: 12),
          Card(
            child: Padding(
              padding: const EdgeInsets.all(14),
              child: Row(
                children: [
                  Expanded(
                    child: TextField(
                      controller: _codeCtrl,
                      decoration: InputDecoration(hintText: widget.s.redeemTitle),
                    ),
                  ),
                  const SizedBox(width: 8),
                  FilledButton(
                    onPressed: _redeeming ? null : _redeem,
                    child: Text(widget.s.redeemAction),
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 16),
          ...c.storeItems.map((item) {
            final unlocked = acc?.isUnlocked(item.id) ?? false;
            return Padding(
              padding: const EdgeInsets.only(bottom: 10),
              child: Card(
                child: Padding(
                  padding: const EdgeInsets.all(14),
                  child: Row(
                    children: [
                      SubjectIconBox(itemId: item.id),
                      const SizedBox(width: 12),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(item.title, style: const TextStyle(fontWeight: FontWeight.w800)),
                            Text(item.desc, style: const TextStyle(fontSize: 12)),
                          ],
                        ),
                      ),
                      const SizedBox(width: 8),
                      if (unlocked)
                        Column(
                          children: [
                            PulsingBadge.active(label: widget.s.activeBadge),
                            const SizedBox(height: 6),
                            FilledButton(
                              onPressed: () => c.setTab(1),
                              child: Text(widget.s.oneTimeSolve),
                            ),
                          ],
                        )
                      else
                        FilledButton(
                          onPressed: () => _openPaySheet(item.title, item.price, [item.id]),
                          child: Text('${item.price} ج'),
                        ),
                    ],
                  ),
                ),
              ),
            );
          }),
          const SizedBox(height: 16),
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(widget.s.customBuilder, style: const TextStyle(fontWeight: FontWeight.w900, fontSize: 16)),
                  const SizedBox(height: 8),
                  ...c.storeItems.map((item) => CheckboxListTile(
                        value: _pickedCustom.contains(item.id),
                        onChanged: (v) => setState(() {
                          if (v == true) _pickedCustom.add(item.id);
                          else _pickedCustom.remove(item.id);
                        }),
                        secondary: SubjectIconBox(itemId: item.id, size: 30),
                        title: Text(item.title, style: const TextStyle(fontSize: 13.5)),
                        subtitle: Text('${item.price} ج'),
                      )),
                  const Divider(),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Text('الصافي: ${quote.total} ج (خصم ${quote.discount} ج)', style: const TextStyle(fontWeight: FontWeight.w900)),
                      FilledButton(
                        onPressed: _pickedCustom.isEmpty
                            ? null
                            : () => _openPaySheet('باقة مخصصة', quote.total, _pickedCustom.toList()),
                        child: Text(widget.s.payCustom),
                      ),
                    ],
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 16),
          Row(
            children: [
              _supportTile(Icons.chat_rounded, widget.s.whatsapp, const Color(0xFF25D366), AppConfig.supportWhatsappUrl),
              const SizedBox(width: 8),
              _supportTile(Icons.mail_rounded, widget.s.email, const Color(0xFFFB7185), 'mailto:${AppConfig.supportEmail}'),
              const SizedBox(width: 8),
              _supportTile(Icons.language_rounded, widget.s.website, const Color(0xFF38BDF8), AppConfig.developerWebUrl),
            ],
          ),
        ],
      ),
    );
  }

  Widget _supportTile(IconData icon, String label, Color color, String url) {
    return Expanded(
      child: InkWell(
        onTap: () => launchUrl(Uri.parse(url), mode: LaunchMode.externalApplication),
        child: Card(
          child: Padding(
            padding: const EdgeInsets.symmetric(vertical: 14),
            child: Column(
              children: [
                Icon(icon, color: color, size: 26),
                const SizedBox(height: 6),
                Text(label, style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 12.5)),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
