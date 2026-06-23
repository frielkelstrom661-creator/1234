import 'package:flutter/material.dart';
import '../models/item.dart';
import '../services/api_service.dart';

class DesktopDashboard extends StatefulWidget {
  const DesktopDashboard({super.key});

  @override
  State<DesktopDashboard> createState() => _DesktopDashboardState();
}

class _DesktopDashboardState extends State<DesktopDashboard> {
  final ApiService apiService = ApiService();
  late Future<List<Item>> futureItems;
  List<Item> _items = [];
  bool _sortAscending = true;
  int _sortColumnIndex = 0;

  @override
  void initState() {
    super.initState();
    _loadItems();
  }

  void _loadItems() {
    setState(() {
      futureItems = apiService.fetchItems().then((items) {
        _items = items;
        return items;
      });
    });
  }

  void _sort<T>(Comparable<T> Function(Item item) getField, int columnIndex, bool ascending) {
    _items.sort((a, b) {
      if (!ascending) {
        final Item c = a;
        a = b;
        b = c;
      }
      final Comparable<T> aValue = getField(a);
      final Comparable<T> bValue = getField(b);
      return Comparable.compare(aValue, bValue);
    });
    setState(() {
      _sortColumnIndex = columnIndex;
      _sortAscending = ascending;
    });
  }

  Color _getRowColor(Item item) {
    if (item.quantity == 0) {
      return Colors.red.shade100;
    } else if (item.quantity < item.minStock) {
      return Colors.yellow.shade100;
    }
    return Colors.green.shade50;
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Склад МедСнаб - Дашборд (ПК)'),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: _loadItems,
          ),
        ],
      ),
      body: FutureBuilder<List<Item>>(
        future: futureItems,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) {
            return const Center(child: CircularProgressIndicator());
          } else if (snapshot.hasError) {
            return Center(child: Text('Ошибка: ${snapshot.error}'));
          } else if (!snapshot.hasData || snapshot.data!.isEmpty) {
            return const Center(child: Text('Нет данных'));
          }

          return SingleChildScrollView(
            scrollDirection: Axis.vertical,
            child: SingleChildScrollView(
              scrollDirection: Axis.horizontal,
              child: DataTable(
                sortColumnIndex: _sortColumnIndex,
                sortAscending: _sortAscending,
                columns: [
                  DataColumn(
                    label: const Text('ID'),
                    onSort: (columnIndex, ascending) => _sort<num>((item) => item.id, columnIndex, ascending),
                  ),
                  DataColumn(
                    label: const Text('Наименование'),
                    onSort: (columnIndex, ascending) => _sort<String>((item) => item.name, columnIndex, ascending),
                  ),
                  DataColumn(
                    label: const Text('Категория'),
                    onSort: (columnIndex, ascending) => _sort<String>((item) => item.category, columnIndex, ascending),
                  ),
                  DataColumn(
                    label: const Text('Остаток'),
                    onSort: (columnIndex, ascending) => _sort<num>((item) => item.quantity, columnIndex, ascending),
                  ),
                  DataColumn(
                    label: const Text('Мин. остаток'),
                    onSort: (columnIndex, ascending) => _sort<num>((item) => item.minStock, columnIndex, ascending),
                  ),
                  DataColumn(
                    label: const Text('Цена'),
                    onSort: (columnIndex, ascending) => _sort<num>((item) => item.basePrice ?? 0, columnIndex, ascending),
                  ),
                ],
                rows: _items.map((item) {
                  return DataRow(
                    color: WidgetStateProperty.resolveWith<Color?>((Set<WidgetState> states) {
                      return _getRowColor(item);
                    }),
                    cells: [
                      DataCell(Text(item.id.toString())),
                      DataCell(Text(item.name)),
                      DataCell(Text(item.category)),
                      DataCell(Text('${item.quantity} ${item.unit}')),
                      DataCell(Text('${item.minStock}')),
                      DataCell(Text(item.basePrice?.toString() ?? '-')),
                    ],
                  );
                }).toList(),
              ),
            ),
          );
        },
      ),
    );
  }
}
