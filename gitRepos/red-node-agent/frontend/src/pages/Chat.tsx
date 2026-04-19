import { useState } from "react"
import { ChatMessage } from "@/components/ChatMessage"
import { PlanPreview } from "@/components/PlanPreview"
import { Button } from "@/components/ui/button"
import { Textarea } from "@/components/ui/textarea"

interface Message {
  role: "user" | "assistant"
  content: string
}

interface Plan {
  steps: string[]
  estimated_time: string
  notes: string
}

export default function Chat() {
  const [messages, setMessages] = useState<Message[]>([
    { role: "assistant", content: "你好！我是小红书内容分析助手。告诉我你想做什么：\n• 搜索并分析特定话题的爆款内容\n• 生成技术博客\n• 追踪热点话题\n• 管理关键词" }
  ])
  const [input, setInput] = useState("")
  const [pendingPlan, setPendingPlan] = useState<Plan | null>(null)
  const [loading, setLoading] = useState(false)

  const sendMessage = async () => {
    if (!input.trim()) return

    setLoading(true)
    const userMessage = input
    setMessages(prev => [...prev, { role: "user", content: userMessage }])
    setInput("")

    try {
      const response = await fetch("http://localhost:8000/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: userMessage })
      })

      const data = await response.json()

      if (data.type === "plan") {
        setPendingPlan(data.plan)
        setMessages(prev => [...prev, {
          role: "assistant",
          content: `${data.message}\n\n我将执行以下计划：\n${data.plan.steps.map((s: string, i: number) => `${i+1}. ${s}`).join('\n')}`
        }])
      } else {
        setMessages(prev => [...prev, {
          role: "assistant",
          content: data.message
        }])
      }
    } catch (error) {
      setMessages(prev => [...prev, {
        role: "assistant",
        content: "抱歉，发生了错误。请稍后重试。"
      }])
    }

    setLoading(false)
  }

  return (
    <div className="flex flex-col h-screen p-4 max-w-3xl mx-auto">
      <div className="flex-1 overflow-y-auto space-y-4 mb-4">
        {messages.map((msg, i) => (
          <ChatMessage key={i} role={msg.role} content={msg.content} />
        ))}

        {pendingPlan && (
          <PlanPreview
            steps={pendingPlan.steps}
            estimatedTime={pendingPlan.estimated_time}
            notes={pendingPlan.notes}
            onConfirm={() => {
              setPendingPlan(null)
              sendMessage()
            }}
            onCancel={() => setPendingPlan(null)}
          />
        )}
      </div>

      <div className="flex gap-2">
        <Textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="输入你的需求..."
          onKeyDown={(e) => e.key === "Enter" && !e.shiftKey && (e.preventDefault(), sendMessage())}
        />
        <Button onClick={sendMessage} disabled={loading}>
          {loading ? "..." : "发送"}
        </Button>
      </div>
    </div>
  )
}