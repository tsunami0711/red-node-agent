import { Link, useLocation } from "react-router-dom"
import { Card } from "@/components/ui/card"

const navItems = [
  { path: "/", label: "对话", icon: "💬" },
  { path: "/dashboard", label: "管理后台", icon: "📊" },
  { path: "/tech-blog", label: "技术博客", icon: "📝" },
  { path: "/hot-topics", label: "热点话题", icon: "🔥" },
  { path: "/keywords", label: "关键词管理", icon: "🔑" },
]

export function Sidebar() {
  const location = useLocation()

  return (
    <Card className="w-64 h-screen p-4">
      <h1 className="text-xl font-bold mb-6">📕 小红书分析器</h1>
      <nav className="space-y-2">
        {navItems.map(item => (
          <Link
            key={item.path}
            to={item.path}
            className={`flex items-center gap-2 p-2 rounded hover:bg-muted ${
              location.pathname === item.path ? "bg-muted" : ""
            }`}
          >
            <span>{item.icon}</span>
            <span>{item.label}</span>
          </Link>
        ))}
      </nav>
    </Card>
  )
}
