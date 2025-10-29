import { ClickBadge } from "@/components/click_badge.tsx";

export default function ProfileMenu({
    weightingId, setWeightingId
}: {
    weightingId: number;
    setWeightingId: (id: number) => void;
}) {
    return (
        <div className="flex gap-2 w-full items-center justify-center">
            <span className="text-sm shrink-0">
                Choix du profil :
            </span>
            <div className="flex gap-1">
                <ClickBadge
                    onClick={() => setWeightingId(1)}
                    active={weightingId == 1}
                >
                    Communication
                </ClickBadge>
                <ClickBadge
                    onClick={() => setWeightingId(2)}
                    active={weightingId == 2}
                >
                    Chargée de recherche et enseignement
                </ClickBadge>
                <ClickBadge
                    onClick={() => setWeightingId(3)}
                    active={weightingId == 3}
                >
                    Personnalisé
                </ClickBadge>
            </div>
        </div>
    );
}
