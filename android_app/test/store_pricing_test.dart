import 'package:flutter_test/flutter_test.dart';
import 'package:m_adel_native/data/models/models.dart';

void main() {
  const sampleItems = [
    StoreItem(id: 'js', title: 'JS', short: 'JS', price: 70, desc: '', courseKeys: ['qureo_g1_js']),
    StoreItem(id: 'py', title: 'PY', short: 'PY', price: 50, desc: '', courseKeys: ['qureo_g2_py']),
    StoreItem(id: 'fin', title: 'FIN', short: 'FIN', price: 40, desc: '', courseKeys: ['spx_g2_fin']),
  ];

  test('Single item has no custom discount', () {
    final q = CustomQuote.compute(sampleItems, {'js'});
    expect(q.subtotal, 70);
    expect(q.discount, 0);
    expect(q.total, 70);
  });

  test('Two or more items apply 10% custom discount', () {
    final q = CustomQuote.compute(sampleItems, {'js', 'py'});
    expect(q.subtotal, 120);
    expect(q.discount, 12);
    expect(q.total, 108);
  });
}
