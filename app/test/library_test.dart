import 'dart:convert';
import 'dart:io';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hai_dat/catalog.dart';
import 'package:hai_dat/main.dart';
import 'package:shared_preferences/shared_preferences.dart';

void main() {
  final library = Library.fromJson(
    jsonDecode(File('assets/library.json').readAsStringSync()) as Json,
  );
  test('actual metadata, normalized search and source safety', () {
    expect(library.select(Collection.ancestors), hasLength(20));
    expect(library.select(Collection.repertoire), hasLength(72));
    expect(library.select(Collection.lyrics), hasLength(308));
    expect(
      library.select(Collection.ancestors, query: 'luu thuy'),
      hasLength(1),
    );
    expect(library.select(Collection.lyrics, query: 'khongcozzzzz'), isEmpty);
    expect(
      library.select(Collection.ancestors, group: 'Sáu Bắc'),
      hasLength(6),
    );
    expect(
      library.select(Collection.saved, saved: {'to-1'}).single.title,
      'Lưu Thủy Trường',
    );
    expect(
      library
          .select(Collection.ancestors)
          .first
          .sources
          .any((s) => s.url.contains('youtube.com/watch')),
      true,
    );
    expect(const Source('bad', 'javascript:alert(1)').safeUri, isNull);
    expect(const Source('bad', 'https://u:p@example.com/').safeUri, isNull);
    expect(const Source('ok', 'https://example.com/').safeUri, isNotNull);
    expect(normalize('Đờn ca tài tử'), 'don ca tai tu');
  });

  testWidgets(
    'offline catalog: search, navigate, persist favorite, open detail',
    (tester) async {
      tester.view.physicalSize = const Size(390, 844);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      SharedPreferences.setMockInitialValues({});
      final prefs = await SharedPreferences.getInstance();
      await tester.pumpWidget(HaiDatApp(library: library, preferences: prefs));
      await tester.pumpAndSettle();
      expect(find.text('20 mục · Có dữ liệu ngoại tuyến'), findsOneWidget);
      await tester.enterText(find.byType(TextField), 'luu thuy');
      await tester.pumpAndSettle();
      expect(find.text('1 kết quả'), findsOneWidget);
      await tester.tap(find.byTooltip('Lưu Lưu Thủy Trường'));
      await tester.pumpAndSettle();
      expect(prefs.getStringList('favorites.v1'), ['to-1']);
      await tester.tap(find.text('Lưu Thủy Trường'));
      await tester.pumpAndSettle();
      expect(find.text('Hồ sơ nghiên cứu'), findsOneWidget);
      expect(find.textContaining('Nguồn tham khảo'), findsOneWidget);
      await tester.tap(find.byType(BackButton));
      await tester.pumpAndSettle();
      await tester.tap(find.text('Đã lưu'));
      await tester.pumpAndSettle();
      expect(find.text('Lưu Thủy Trường'), findsOneWidget);
      // Restart the UI: the persisted favorite is read again.
      await tester.pumpWidget(const SizedBox());
      await tester.pumpAndSettle();
      await tester.pumpWidget(HaiDatApp(library: library, preferences: prefs));
      await tester.pumpAndSettle();
      await tester.tap(find.text('Đã lưu'));
      await tester.pumpAndSettle();
      expect(find.text('Lưu Thủy Trường'), findsOneWidget);
      expect(tester.takeException(), isNull);
    },
  );

  testWidgets('desktop navigation and full collections', (tester) async {
    tester.view.physicalSize = const Size(1200, 800);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    SharedPreferences.setMockInitialValues({});
    await tester.pumpWidget(
      HaiDatApp(
        library: library,
        preferences: await SharedPreferences.getInstance(),
      ),
    );
    await tester.pumpAndSettle();
    expect(find.byType(NavigationRail), findsOneWidget);
    await tester.tap(find.text('Bài bản'));
    await tester.pumpAndSettle();
    expect(find.text('72 mục · Có dữ liệu ngoại tuyến'), findsOneWidget);
    await tester.tap(find.text('Điệu lý'));
    await tester.pumpAndSettle();
    expect(find.text('308 mục · Có dữ liệu ngoại tuyến'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });
}
