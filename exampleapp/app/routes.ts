import { type RouteConfig, index, route } from "@react-router/dev/routes";

export default [
	index("routes/home.tsx"),
	route("profile", "routes/profile.tsx"),
	route("login", "routes/login.tsx"),
	route("register", "routes/register.tsx"),
	route("change-password", "routes/change-password.tsx"),
	route("*", "routes/not-found.tsx"),
] satisfies RouteConfig;
