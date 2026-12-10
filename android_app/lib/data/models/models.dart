class CourseItem {
  final String key;
  final String title;
  final String desc;
  final String kind;
  final List<String> platforms;

  const CourseItem({
    required this.key,
    required this.title,
    required this.desc,
    required this.kind,
    required this.platforms,
  });

  factory CourseItem.fromJson(Map<String, dynamic> j) => CourseItem(
        key: j['key']?.toString() ?? '',
        title: j['title']?.toString() ?? '',
        desc: j['desc']?.toString() ?? '',
        kind: j['kind']?.toString() ?? 'course',
        platforms: (j['platforms'] as List? ?? []).map((e) => e.toString()).toList(),
      );
}

class GradeCatalog {
  final String id;
  final String name;
  final String tag;
  final bool isNew;
  final bool isSolo;
  final String theme;
  final List<CourseItem> items;

  const GradeCatalog({
    required this.id,
    required this.name,
    required this.tag,
    required this.isNew,
    required this.isSolo,
    required this.theme,
    required this.items,
  });

  factory GradeCatalog.fromJson(Map<String, dynamic> j) => GradeCatalog(
        id: j['id'].toString(),
        name: j['name']?.toString() ?? '',
        tag: j['tag']?.toString() ?? '',
        isNew: j['is_new'] == true,
        isSolo: j['is_solo'] == true,
        theme: j['theme']?.toString() ?? '',
        items: (j['items'] as List? ?? [])
            .map((e) => CourseItem.fromJson(e as Map<String, dynamic>))
            .toList(),
      );
}

class StoreItem {
  final String id;
  final String title;
  final String short;
  final int price;
  final String desc;
  final List<String> courseKeys;

  const StoreItem({
    required this.id,
    required this.title,
    required this.short,
    required this.price,
    required this.desc,
    required this.courseKeys,
  });

  factory StoreItem.fromJson(Map<String, dynamic> j) => StoreItem(
        id: j['id']?.toString() ?? '',
        title: j['title']?.toString() ?? '',
        short: j['short']?.toString() ?? '',
        price: (j['price'] as num?)?.toInt() ?? 0,
        desc: j['desc']?.toString() ?? '',
        courseKeys: (j['course_keys'] as List? ?? []).map((e) => e.toString()).toList(),
      );
}

class StoreBundle {
  final String id;
  final String title;
  final List<String> items;
  final int price;
  final int originalPrice;
  final String badge;

  const StoreBundle({
    required this.id,
    required this.title,
    required this.items,
    required this.price,
    required this.originalPrice,
    required this.badge,
  });

  factory StoreBundle.fromJson(Map<String, dynamic> j) => StoreBundle(
        id: j['id']?.toString() ?? '',
        title: j['title']?.toString() ?? '',
        items: (j['items'] as List? ?? []).map((e) => e.toString()).toList(),
        price: (j['price'] as num?)?.toInt() ?? 0,
        originalPrice: (j['original_price'] as num?)?.toInt() ?? 0,
        badge: j['badge']?.toString() ?? '',
      );
}

class UserAccount {
  final String code;
  final int diamonds;
  final Map<String, int> entitlements;

  const UserAccount({
    required this.code,
    required this.diamonds,
    required this.entitlements,
  });

  factory UserAccount.fromJson(Map<String, dynamic> j) {
    final raw = (j['entitlements'] ?? j['unlocks']) as Map? ?? {};
    return UserAccount(
      code: j['account_code']?.toString() ?? j['code']?.toString() ?? 'M.Adel000000',
      diamonds: (j['diamonds'] as num?)?.toInt() ?? 5,
      entitlements: raw.map((k, v) => MapEntry(k.toString(), (v as num).toInt())),
    );
  }

  bool isUnlocked(String itemId) => (entitlements[itemId] ?? 0) > 0;
}

class CustomQuote {
  final int subtotal;
  final int discount;
  final int total;

  const CustomQuote({required this.subtotal, required this.discount, required this.total});

  static CustomQuote compute(List<StoreItem> allItems, Set<String> selectedIds) {
    int sub = 0;
    for (final item in allItems) {
      if (selectedIds.contains(item.id)) sub += item.price;
    }
    final disc = selectedIds.length >= 2 ? (sub * 0.10).round() : 0;
    return CustomQuote(subtotal: sub, discount: disc, total: sub - disc);
  }
}

class OrderRecord {
  final String orderId;
  final String packageTitle;
  final int amountEgp;
  final String status;

  const OrderRecord({
    required this.orderId,
    required this.packageTitle,
    required this.amountEgp,
    required this.status,
  });

  factory OrderRecord.fromJson(Map<String, dynamic> j) => OrderRecord(
        orderId: j['order_id']?.toString() ?? '',
        packageTitle: j['package_title']?.toString() ?? '',
        amountEgp: (j['amount_egp'] as num?)?.toInt() ?? 0,
        status: j['status']?.toString() ?? 'pending',
      );
}
