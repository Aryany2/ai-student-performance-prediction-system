from server.auth import verify_password
hash_str = "$2b$12$MrqmwV./.x8a2VNFqZJywefx8nb7GD0NBnts2aAmS/paOAxMB9Edu"
print("Verify result:", verify_password('admin123', hash_str))
