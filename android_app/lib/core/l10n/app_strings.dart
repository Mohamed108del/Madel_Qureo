class AppStrings {
  final bool isAr;
  const AppStrings(this.isAr);

  String get appName => isAr ? 'حَلّها — M.ADEL' : 'Hallaha — M.ADEL';
  String get navHome => isAr ? 'الرئيسية' : 'Home';
  String get navStart => isAr ? 'ابدأ الحل' : 'Solve';
  String get navStore => isAr ? 'المتجر' : 'Store';
  String get navAccount => isAr ? 'حسابي' : 'Account';
  String get settings => isAr ? 'الإعدادات' : 'Settings';
  String get heroTitle => isAr ? 'خلّص منهجك كله' : 'Finish Your Curriculum';
  String get heroAccent => isAr ? 'من غير ما تفتح درس' : 'Automated & Tracked';
  String get heroLead => isAr
      ? 'اختار صفك، اكتب كود الطالب وكلمة المرور، وتابع التقدم والنتيجة لحظة بلحظة.'
      : 'Pick your grade, enter student credentials, and track live chapter progress.';
  String get startNow => isAr ? 'ابدأ الحل دلوقتي' : 'Start Solving';
  String get pickGrade => isAr ? 'اختار صفك' : 'Choose Your Track';
  String get darkMode => isAr ? 'الوضع الليلي' : 'Dark Mode';
  String get lightMode => isAr ? 'الوضع النهاري' : 'Light Mode';
  String get colorThemes => isAr ? 'ثيم الألوان' : 'Color Themes';
  String get language => isAr ? 'اللغة' : 'Language';
  String get accountCode => isAr ? 'كود حسابك الخاص' : 'Account Code';
  String get diamonds => isAr ? 'رصيد الألماس' : 'Diamonds';
  String get redeemTitle => isAr ? 'تفعيل كود' : 'Redeem Activation Code';
  String get redeemAction => isAr ? 'تفعيل' : 'Activate';
  String get activeBadge => isAr ? 'مفعّل' : 'ACTIVE';
  String get oneTimeSolve => isAr ? 'حل مرة واحدة' : '1x Full Solve';
  String get payNow => isAr ? 'دفع' : 'Pay';
  String get customBuilder => isAr ? 'اختار انت المواد — خصم 10%' : 'Custom Bundle — 10% OFF';
  String get payCustom => isAr ? 'ادفع الباقة المخصصة' : 'Pay Custom Bundle';
  String get supportTitle => isAr ? 'تواصل مع المطور' : 'Developer Support';
  String get whatsapp => isAr ? 'واتساب' : 'WhatsApp';
  String get email => isAr ? 'البريد' : 'Email';
  String get website => isAr ? 'الموقع' : 'Website';
}
