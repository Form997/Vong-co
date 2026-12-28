import 'dart:convert';
import 'package:flutter/services.dart';

enum Collection { ancestors, repertoire, lyrics, saved }

extension CollectionText on Collection {
  String get title => switch (this) {
    Collection.ancestors => '20 bản Tổ',
    Collection.repertoire => '72 bài bản',
    Collection.lyrics => 'Điệu lý',
    Collection.saved => 'Đã lưu',
  };
}

typedef Json = Map<String, dynamic>;
List<Json> maps(dynamic value) => (value as List).cast<Json>();
String field(Json data, String key) => (data[key] ?? '').toString();

class Source {
  const Source(this.name, this.url, [this.detail = '']);
  final String name, url, detail;
  Uri? get safeUri {
    final uri = Uri.tryParse(url);
    if (uri == null ||
        !['https', 'http'].contains(uri.scheme) ||
        uri.host.isEmpty ||
        uri.userInfo.isNotEmpty) {
      return null;
    }
    return uri;
  }
}

class Entry {
  const Entry({
    required this.id,
    required this.title,
    required this.group,
    required this.collection,
    required this.status,
    this.details = const [],
    this.sources = const [],
    this.alias = '',
  });
  final String id, title, group, status, alias;
  final Collection collection;
  final List<String> details;
  final List<Source> sources;
  String get search =>
      normalize('$title $alias $group $id ${details.join(' ')}');
}

String normalize(String text) {
  var value = text.toLowerCase();
  const table = {
    'a': 'àáạảãâầấậẩẫăằắặẳẵ',
    'e': 'èéẹẻẽêềếệểễ',
    'i': 'ìíịỉĩ',
    'o': 'òóọỏõôồốộổỗơờớợởỡ',
    'u': 'ùúụủũưừứựửữ',
    'y': 'ỳýỵỷỹ',
    'd': 'đ',
  };
  for (final item in table.entries) {
    for (final char in item.value.split('')) {
      value = value.replaceAll(char, item.key);
    }
  }
  return value.replaceAll(RegExp(r'[\u0300-\u036f]'), '').trim();
}

class Library {
  const Library(this.entries, this.revision, this.notice);
  final List<Entry> entries;
  final String revision, notice;

  static Future<Library> load() async => Library.fromJson(
    jsonDecode(await rootBundle.loadString('assets/library.json')) as Json,
  );

  factory Library.fromJson(Json data) {
    final ancestors = data['to'] as Json;
    final repertoire = data['repertoire'] as Json;
    final lyrics = data['ly'] as Json;
    final videos = data['performance'] as Json;
    final sources72 = {
      for (final s in maps(repertoire['sources'])) field(s, 'id'): s,
    };
    final sourceLy = lyrics['sources'] as Json;
    final groups72 = {
      for (final g in maps(repertoire['groups']))
        field(g, 'id'): field(g, 'label'),
    };
    final videoByPiece = {
      for (final p in maps(videos['pieces']))
        field(p, 'piece_id'): maps(p['links']),
    };
    final all = <Entry>[];
    for (final p in maps(ancestors['items'])) {
      final variants = maps(p['variants']);
      final video = videoByPiece[field(p, 'id')] ?? [];
      all.add(
        Entry(
          id: 'to-${field(p, 'id')}',
          title: field(p, 'title'),
          group: field(p, 'family_label'),
          collection: Collection.ancestors,
          status: 'Chưa nghiệm thu diễn xướng',
          alias: (p['aliases'] as List).join(' · '),
          details: [
            if (field(p, 'research_note').isNotEmpty) field(p, 'research_note'),
            for (final v in variants)
              '${field(v, 'label')} — ${field(v, 'qualification')}',
          ],
          sources: [
            for (final v in variants)
              Source(
                field(v, 'label'),
                field(v, 'reference_url'),
                field(v, 'qualification'),
              ),
            for (final v in video)
              Source(
                'Video · ${field(v, 'channel')}',
                field(v, 'watch_url'),
                '${field(v, 'title')}\n${field(v, 'scope')} · Chưa nghiệm thu',
              ),
          ],
        ),
      );
    }
    for (final p in maps(repertoire['entries'])) {
      all.add(
        Entry(
          id: field(p, 'id'),
          title: field(p, 'display_label'),
          group: groups72[field(p, 'group')] ?? field(p, 'group'),
          collection: Collection.repertoire,
          status: p['label_kind'] == 'structural_slot_not_source_title'
              ? 'Vị trí cấu trúc · chưa xác minh dị bản'
              : 'Danh mục đối chiếu · chưa nghiệm thu',
          details: [
            if (field(p, 'note').isNotEmpty) field(p, 'note'),
            if (field(p, 'source_locator').isNotEmpty)
              field(p, 'source_locator'),
            field(repertoire, 'attribution'),
            field(repertoire, 'scope'),
          ],
          sources: [
            for (final id in (p['sources'] as List))
              if (sources72[id] case final source?)
                Source(
                  field(source, 'title'),
                  field(source, 'url'),
                  field(source, 'locator'),
                ),
          ],
        ),
      );
    }
    for (final p in maps(lyrics['items'])) {
      all.add(
        Entry(
          id: field(p, 'id'),
          title: field(p, 'name'),
          group: field(p, 'zone'),
          collection: Collection.lyrics,
          status: field(p, 'level'),
          alias: field(p, 'alias'),
          details: [field(p, 'cat'), field(p, 'loc')],
          sources: [
            for (final id in (p['src'] as List))
              if (sourceLy[id] case final Json source)
                Source(field(source, 'name'), field(source, 'url')),
          ],
        ),
      );
    }
    if (all.map((x) => x.id).toSet().length != all.length) {
      throw const FormatException('Trùng mã danh mục');
    }
    return Library(
      List.unmodifiable(all),
      field(data, 'source_revision'),
      field(ancestors, 'verification_notice'),
    );
  }
  List<Entry> select(
    Collection collection, {
    String query = '',
    String? group,
    Set<String> saved = const {},
  }) {
    final words = normalize(
      query,
    ).split(RegExp(r'\s+')).where((x) => x.isNotEmpty);
    return entries
        .where(
          (e) =>
              (collection == Collection.saved
                  ? saved.contains(e.id)
                  : e.collection == collection) &&
              (group == null || e.group == group) &&
              words.every((w) => e.search.contains(w)),
        )
        .toList();
  }
}
