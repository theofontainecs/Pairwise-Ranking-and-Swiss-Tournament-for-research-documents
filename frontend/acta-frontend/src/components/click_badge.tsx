import { Badge } from "./ui/badge";

interface ClickBadgeProps {
  children: React.ReactNode;
  onClick?: () => void;
  active?: boolean;
}

export function ClickBadge({ children, onClick, active = false }: ClickBadgeProps) {
  return (
    <Badge 
      variant={active ? "default" : "outline"} 
      className="cursor-pointer transition-none" 
      onClick={onClick}
    >
      {children}
    </Badge>
  );
}