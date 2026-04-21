class ProductModel {
  final String name;
  final int id; // added apr
  final String details;
  final String imageUrl;
  final List<String> ingredients; // المكونات
  bool isSelected;

  ProductModel({
    required this.id, // apr
    required this.name,
    required this.details,
    required this.imageUrl,
    required this.ingredients,
    this.isSelected = false,
  });
}