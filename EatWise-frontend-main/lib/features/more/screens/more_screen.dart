import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import '../../profile/screens/profile_screen.dart'; 
import '../../allergy/screens/allergy_notifications_screen.dart'; 
import '../../auth/screens/login_screen.dart';

class MoreScreen extends StatefulWidget {
  final String accessToken;
  const MoreScreen({super.key, required this.accessToken});

  @override
  State<MoreScreen> createState() => _MoreScreenState();
}

class _MoreScreenState extends State<MoreScreen> {
  Map<String, dynamic>? profileData;
  bool isLoading = true;

  @override
  void initState() {
    super.initState();
    _loadProfile();
  }

  Future<void> _loadProfile() async {
    try {
      final response = await http.get(
        Uri.parse("http://127.0.0.1:8000/api/accounts/me/"),
        headers: {"Authorization": "Bearer ${widget.accessToken}"},
      );
      
      if (response.statusCode == 200) {
        setState(() {
          profileData = jsonDecode(response.body);
          isLoading = false;
        });
      } else {
        setState(() => isLoading = false);
      }
    } catch (e) {
      setState(() => isLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    if (isLoading) return const Scaffold(body: Center(child: CircularProgressIndicator()));

    return Scaffold(
      backgroundColor: const Color(0xFFF9F9F9),
      appBar: AppBar(
        title: const Text("More", style: TextStyle(color: Colors.black, fontWeight: FontWeight.bold)),
        backgroundColor: Colors.transparent,
        elevation: 0,
        centerTitle: true,
      ),
      body: ListView(
        padding: const EdgeInsets.all(20),
        children: [
          _buildSectionHeader("ACCOUNT"),
          _buildCard(
            context,
            icon: Icons.person_outline,
            title: profileData?["full_name"] ?? "User",
            isProfile: true,
            onTap: () async {
              final updated = await Navigator.push(
                context, 
                MaterialPageRoute(builder: (_) => ProfileScreen(accessToken: widget.accessToken)),
              );
              if (updated == true) _loadProfile();
            },
          ),
          const SizedBox(height: 25),
          _buildSectionHeader("PREFERENCES"),
          _buildCard(
            context,
            icon: Icons.shield_outlined,
            title: "Allergy Notifications",
            badge: "1 New",
            onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => const AllergyNotificationsScreen())),
          ),
          const SizedBox(height: 25),
          _buildSectionHeader("SYSTEM"),
          _buildCard(
            context,
            icon: Icons.logout,
            title: "Log Out",
            isLogout: true,
            onTap: () {
              Navigator.pushAndRemoveUntil(
                context, 
                MaterialPageRoute(builder: (_) => const LoginScreen()), 
                (route) => false
              );
            },
          ),
        ],
      ),
    );
  }

  Widget _buildSectionHeader(String title) => Text(
    title, 
    style: const TextStyle(fontWeight: FontWeight.bold, color: Colors.grey, fontSize: 12),
  );

  Widget _buildCard(
    BuildContext context, {
    required IconData icon,
    required String title,
    String? badge,
    bool isProfile = false,
    bool isLogout = false,
    required VoidCallback onTap,
  }) {
    return Card(
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(15)),
      child: ListTile(
        onTap: onTap,
        leading: isProfile 
            ? Container(
                padding: const EdgeInsets.all(8),
                decoration: const BoxDecoration(color: Colors.white, shape: BoxShape.circle),
                child: const Icon(Icons.person, color: Colors.black),
              )
            : Icon(icon, color: isLogout ? Colors.redAccent : Colors.grey),
        title: Text(title, style: TextStyle(fontWeight: FontWeight.bold, color: isLogout ? Colors.redAccent : Colors.black)),
        trailing: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            if (badge != null)
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2), 
                decoration: BoxDecoration(color: Colors.orange.withOpacity(0.1), borderRadius: BorderRadius.circular(10)), 
                child: Text(badge, style: const TextStyle(fontSize: 12, color: Colors.orange))
              ),
            if (!isLogout) const SizedBox(width: 8),
            if (!isLogout) const Icon(Icons.arrow_forward_ios, size: 16),
          ],
        ),
      ),
    );
  }
}