import { type RouteConfig, index, route, layout } from "@react-router/dev/routes";

export default [
	index("routes/home.tsx"),
	route("profile", "routes/profile.tsx"),
	route("login", "routes/login.tsx"),
	route("register", "routes/register.tsx"),
	route("change-password", "routes/change-password.tsx"),
	route("resources", "routes/resources.tsx"),
	route("resources/:id", "routes/resources.$id.tsx"),

	layout("routes/admin/layout.tsx", [
		route("admin/resources", "routes/admin/resources.tsx"),
		route("admin/roles", "routes/admin/roles.tsx"),
		route("admin/permissions", "routes/admin/permissions.tsx"),
		route("admin/users", "routes/admin/users.tsx"),
	]),

	route("*", "routes/not-found.tsx"),
] satisfies RouteConfig;
