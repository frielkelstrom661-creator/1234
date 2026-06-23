class Item {
  final int id;
  final String name;
  final String category;
  final String unit;
  final double? basePrice;
  final double minStock;
  final double quantity;

  Item({
    required this.id,
    required this.name,
    required this.category,
    required this.unit,
    this.basePrice,
    required this.minStock,
    required this.quantity,
  });

  factory Item.fromJson(Map<String, dynamic> json) {
    return Item(
      id: json['id'],
      name: json['name'],
      category: json['category'] ?? 'Общее',
      unit: json['unit'] ?? 'шт',
      basePrice: json['base_price']?.toDouble(),
      minStock: json['min_stock']?.toDouble() ?? 1.0,
      quantity: json['inventory'] != null ? json['inventory']['quantity'].toDouble() : 0.0,
    );
  }
}
