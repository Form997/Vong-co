import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:url_launcher/url_launcher.dart';
import 'catalog.dart';

const jade = Color(0xff184235);
const ivory = Color(0xfff5f3ed);
const gold = Color(0xffdfc183);

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(const HaiDatApp());
}

class HaiDatApp extends StatelessWidget {
  const HaiDatApp({super.key, this.library, this.preferences});
  final Library? library;
  final SharedPreferences? preferences;
  @override
  Widget build(BuildContext context) => MaterialApp(
    title: 'HAI ĐẤT · Vọng cổ',
    debugShowCheckedModeBanner: false,
    locale: const Locale('vi'),
    supportedLocales: const [Locale('vi')],
    localizationsDelegates: GlobalMaterialLocalizations.delegates,
    theme: ThemeData(
      useMaterial3: true,
      colorScheme: ColorScheme.fromSeed(seedColor: jade, surface: ivory),
      scaffoldBackgroundColor: ivory,
      appBarTheme: const AppBarTheme(
        backgroundColor: jade,
        foregroundColor: Colors.white,
      ),
      cardTheme: CardThemeData(
        color: Colors.white,
        elevation: 0,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(14),
          side: const BorderSide(color: Color(0xffd9e1d7)),
        ),
      ),
    ),
    home: Startup(library: library, preferences: preferences),
  );
}

class Startup extends StatefulWidget {
  const Startup({super.key, this.library, this.preferences});
  final Library? library;
  final SharedPreferences? preferences;
  @override
  State<Startup> createState() => _StartupState();
}

class _StartupState extends State<Startup> {
  late Future<(Library, SharedPreferences)> initial = load();
  Future<(Library, SharedPreferences)> load() async => (
    widget.library ?? await Library.load(),
    widget.preferences ?? await SharedPreferences.getInstance(),
  );
  @override
  Widget build(BuildContext context) => FutureBuilder(
    future: initial,
    builder: (context, snapshot) {
      if (snapshot.hasError) {
        return Scaffold(
          body: Center(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                const Text('Không mở được dữ liệu cài sẵn.'),
                FilledButton(
                  onPressed: () => setState(() => initial = load()),
                  child: const Text('Thử lại'),
                ),
              ],
            ),
          ),
        );
      }
      if (!snapshot.hasData) {
        return const Scaffold(
          body: Center(
            child: CircularProgressIndicator(
              semanticsLabel: 'Đang mở thư viện',
            ),
          ),
        );
      }
      final (library, prefs) = snapshot.data!;
      return LibraryScreen(library: library, prefs: prefs);
    },
  );
}

class LibraryScreen extends StatefulWidget {
  const LibraryScreen({super.key, required this.library, required this.prefs});
  final Library library;
  final SharedPreferences prefs;
  @override
  State<LibraryScreen> createState() => _LibraryScreenState();
}

class _LibraryScreenState extends State<LibraryScreen> {
  Collection selected = Collection.ancestors;
  final search = TextEditingController();
  String? group;
  late Set<String> saved = (widget.prefs.getStringList('favorites.v1') ?? [])
      .toSet();
  bool saving = false;
  @override
  void dispose() {
    search.dispose();
    super.dispose();
  }

  Future<void> toggle(Entry e) async {
    if (saving) return;
    final next = Set<String>.of(saved);
    if (!next.remove(e.id)) next.add(e.id);
    setState(() => saving = true);
    try {
      final result = await widget.prefs.setStringList(
        'favorites.v1',
        next.toList()..sort(),
      );
      if (!result) throw StateError('Không lưu được');
      if (mounted) {
        setState(() {
          saved = next;
          if (selected == Collection.saved &&
              group != null &&
              !widget.library
                  .select(selected, saved: saved)
                  .any((entry) => entry.group == group)) {
            group = null;
          }
        });
      }
    } catch (_) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Không lưu được dấu trang.')),
        );
      }
    } finally {
      if (mounted) setState(() => saving = false);
    }
  }

  void change(int index) {
    setState(() {
      selected = Collection.values[index];
      group = null;
      search.clear();
    });
  }

  void showAbout() {
    showDialog<void>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Về HAI ĐẤT'),
        content: SingleChildScrollView(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            mainAxisSize: MainAxisSize.min,
            children: [
              const Text(
                'Ứng dụng độc lập 0.1.0 · Dữ liệu nghiên cứu đi kèm bộ cài.',
              ),
              const SizedBox(height: 12),
              Text(widget.library.notice),
              const SizedBox(height: 12),
              const Text(
                'Không phát bản ghi, không chứa lời ca hoặc ký âm. Nguồn và video ngoài ứng dụng cần Internet. Dấu trang lưu trên thiết bị, không tài khoản.',
              ),
              const SizedBox(height: 12),
              SelectableText('Phiên bản nguồn: ${widget.library.revision}'),
              const SizedBox(height: 8),
              TextButton(
                onPressed: () => openSource(
                  context,
                  const Source(
                    'Bản phát hành',
                    'https://github.com/Form997/Vong-co/releases',
                  ),
                ),
                child: const Text('Xem bản phát hành mới'),
              ),
            ],
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Đóng'),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final unfiltered = widget.library.select(selected, saved: saved);
    final groups =
        unfiltered
            .map((e) => e.group)
            .where((x) => x.isNotEmpty)
            .toSet()
            .toList()
          ..sort();
    final visible = widget.library.select(
      selected,
      query: search.text,
      group: group,
      saved: saved,
    );
    final wide = MediaQuery.sizeOf(context).width >= 760;
    final destinations = const [
      (Icons.library_music_outlined, 'Bản Tổ'),
      (Icons.account_tree_outlined, 'Bài bản'),
      (Icons.music_note_outlined, 'Điệu lý'),
      (Icons.bookmark_outline, 'Đã lưu'),
    ];
    final body = Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Padding(
          padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
          child: DecoratedBox(
            decoration: BoxDecoration(
              color: jade,
              borderRadius: BorderRadius.circular(16),
            ),
            child: Padding(
              padding: const EdgeInsets.all(18),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text(
                    'THƯ VIỆN DI SẢN NAM BỘ',
                    style: TextStyle(
                      color: gold,
                      fontWeight: FontWeight.w600,
                      fontSize: 12,
                    ),
                  ),
                  const SizedBox(height: 6),
                  Text(
                    selected.title,
                    style: const TextStyle(
                      color: Colors.white,
                      fontSize: 28,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  const SizedBox(height: 6),
                  Text(
                    '${unfiltered.length} mục · Có dữ liệu ngoại tuyến',
                    style: const TextStyle(color: Color(0xffe4eae5)),
                  ),
                ],
              ),
            ),
          ),
        ),
        Padding(
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 6),
          child: TextField(
            controller: search,
            onChanged: (_) => setState(() {}),
            decoration: InputDecoration(
              filled: true,
              fillColor: Colors.white,
              prefixIcon: const Icon(Icons.search),
              hintText: 'Tìm tên, dị bản, vùng…',
              suffixIcon: search.text.isEmpty
                  ? null
                  : IconButton(
                      tooltip: 'Xóa tìm kiếm',
                      onPressed: () => setState(search.clear),
                      icon: const Icon(Icons.close),
                    ),
              border: OutlineInputBorder(
                borderRadius: BorderRadius.circular(12),
              ),
            ),
          ),
        ),
        if (groups.isNotEmpty)
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 16),
            child: DropdownButton<String>(
              isExpanded: true,
              value: group ?? '',
              items: [
                const DropdownMenuItem(value: '', child: Text('Tất cả nhóm')),
                for (final g in groups)
                  DropdownMenuItem(
                    value: g,
                    child: Text(g, overflow: TextOverflow.ellipsis),
                  ),
              ],
              onChanged: (value) =>
                  setState(() => group = value == '' ? null : value),
            ),
          ),
        Padding(
          padding: const EdgeInsets.fromLTRB(20, 6, 20, 4),
          child: Text(
            '${visible.length} kết quả',
            style: Theme.of(context).textTheme.labelLarge,
          ),
        ),
        Expanded(
          child: visible.isEmpty
              ? Center(
                  child: Text(
                    selected == Collection.saved && saved.isEmpty
                        ? 'Chạm dấu trang để lưu mục yêu thích.'
                        : 'Không tìm thấy mục phù hợp.',
                  ),
                )
              : ListView.builder(
                  keyboardDismissBehavior:
                      ScrollViewKeyboardDismissBehavior.onDrag,
                  padding: const EdgeInsets.fromLTRB(12, 4, 12, 12),
                  itemCount: visible.length,
                  itemBuilder: (context, i) {
                    final e = visible[i];
                    return Card(
                      child: ListTile(
                        contentPadding: const EdgeInsets.symmetric(
                          horizontal: 14,
                          vertical: 6,
                        ),
                        title: Text(
                          e.title,
                          style: const TextStyle(fontWeight: FontWeight.w600),
                        ),
                        subtitle: Text('${e.group}\n${e.status}'),
                        trailing: IconButton(
                          tooltip: saved.contains(e.id)
                              ? 'Bỏ lưu ${e.title}'
                              : 'Lưu ${e.title}',
                          onPressed: saving ? null : () => toggle(e),
                          icon: Icon(
                            saved.contains(e.id)
                                ? Icons.bookmark
                                : Icons.bookmark_border,
                            color: jade,
                          ),
                        ),
                        onTap: () => Navigator.of(context).push(
                          MaterialPageRoute<void>(
                            builder: (_) => Detail(entry: e),
                          ),
                        ),
                      ),
                    );
                  },
                ),
        ),
      ],
    );
    return Scaffold(
      appBar: AppBar(
        title: Row(
          children: [
            Image.asset(
              'assets/mark.png',
              width: 32,
              height: 32,
              semanticLabel: 'Biểu trưng',
            ),
            const SizedBox(width: 10),
            const Text('HAI ĐẤT'),
          ],
        ),
        actions: [
          IconButton(
            tooltip: 'Thông tin ứng dụng',
            onPressed: showAbout,
            icon: const Icon(Icons.info_outline),
          ),
        ],
      ),
      body: SafeArea(
        child: wide
            ? Row(
                children: [
                  NavigationRail(
                    selectedIndex: selected.index,
                    onDestinationSelected: change,
                    labelType: NavigationRailLabelType.all,
                    destinations: [
                      for (final d in destinations)
                        NavigationRailDestination(
                          icon: Icon(d.$1),
                          label: Text(d.$2),
                        ),
                    ],
                  ),
                  const VerticalDivider(width: 1),
                  Expanded(
                    child: Center(
                      child: ConstrainedBox(
                        constraints: const BoxConstraints(maxWidth: 1150),
                        child: body,
                      ),
                    ),
                  ),
                ],
              )
            : body,
      ),
      bottomNavigationBar: wide
          ? null
          : NavigationBar(
              selectedIndex: selected.index,
              onDestinationSelected: change,
              destinations: [
                for (final d in destinations)
                  NavigationDestination(icon: Icon(d.$1), label: d.$2),
              ],
            ),
    );
  }
}

Future<void> openSource(BuildContext context, Source source) async {
  final uri = source.safeUri;
  if (uri != null) {
    try {
      if (await launchUrl(uri, mode: LaunchMode.externalApplication)) return;
    } catch (_) {
      /* Offer a copy instead; do not open an embedded browser. */
    }
  }
  if (!context.mounted) return;
  ScaffoldMessenger.of(context).showSnackBar(
    const SnackBar(
      content: Text('Không mở được nguồn. Có thể sao chép liên kết.'),
    ),
  );
}

class Detail extends StatelessWidget {
  const Detail({super.key, required this.entry});
  final Entry entry;
  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('Hồ sơ nghiên cứu')),
    body: ListView(
      padding: const EdgeInsets.all(18),
      children: [
        Text(
          entry.group,
          style: const TextStyle(color: jade, fontWeight: FontWeight.bold),
        ),
        const SizedBox(height: 6),
        Text(entry.title, style: Theme.of(context).textTheme.headlineMedium),
        const SizedBox(height: 8),
        Text(entry.status, style: Theme.of(context).textTheme.titleMedium),
        const Divider(height: 32),
        if (entry.alias.isNotEmpty) SelectableText('Tên khác: ${entry.alias}'),
        for (final detail in entry.details.where((d) => d.trim().isNotEmpty))
          Padding(
            padding: const EdgeInsets.only(bottom: 12),
            child: SelectableText(detail),
          ),
        const SizedBox(height: 10),
        Text(
          'Nguồn tham khảo · ${entry.sources.length}',
          style: Theme.of(context).textTheme.titleLarge,
        ),
        const Text('Chỉ liên kết nguồn ngoài; chưa thẩm định diễn xướng.'),
        for (final s in entry.sources)
          Card(
            child: Padding(
              padding: const EdgeInsets.all(14),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    s.name,
                    style: const TextStyle(fontWeight: FontWeight.bold),
                  ),
                  if (s.detail.isNotEmpty) Text(s.detail),
                  if (s.safeUri != null)
                    Wrap(
                      spacing: 8,
                      children: [
                        TextButton.icon(
                          onPressed: () => openSource(context, s),
                          icon: const Icon(Icons.open_in_new),
                          label: const Text('Mở nguồn'),
                        ),
                        TextButton.icon(
                          onPressed: () async {
                            await Clipboard.setData(ClipboardData(text: s.url));
                            if (context.mounted) {
                              ScaffoldMessenger.of(context).showSnackBar(
                                const SnackBar(
                                  content: Text('Đã sao chép liên kết'),
                                ),
                              );
                            }
                          },
                          icon: const Icon(Icons.copy),
                          label: const Text('Sao chép'),
                        ),
                      ],
                    ),
                ],
              ),
            ),
          ),
      ],
    ),
  );
}
