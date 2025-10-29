import {
    Pagination,
    PaginationItem,
    PaginationNext,
    PaginationPrevious,
    PaginationContent,
    PaginationLink, PaginationEllipsis
} from "./ui/pagination";

export function PaginationComponent({ currentPage, setCurrentPage, totalPages }: {
    currentPage: number,
    setCurrentPage: (page: number) => void
    totalPages: number
}) {
    return (
        <Pagination>
            <PaginationContent>
                <PaginationItem>
                    <PaginationPrevious onClick={() => {
                        if (currentPage > 1) {
                            setCurrentPage(currentPage - 1);
                        }
                    }}/>
                </PaginationItem>
                {
                    Array.from({ length: totalPages }, (_, i) => i).map((page) => {
                        if (
                            page === 0 || // First page
                            page === totalPages - 1 || // Last page
                            (page >= currentPage - 2 && page <= currentPage) // Pages around current
                        ) {
                            return (
                                <PaginationItem key={page}>
                                    <PaginationLink
                                        onClick={() => setCurrentPage(page + 1)}
                                        isActive={currentPage === page + 1}
                                    >
                                        {page + 1}
                                    </PaginationLink>
                                </PaginationItem>
                            );
                        }

                        // Add ellipsis after first page if needed
                        if (page === 1 && currentPage > 2) {
                            return <PaginationItem key={`ellipsis-1`}><PaginationEllipsis/></PaginationItem>;
                        }

                        // Add ellipsis before last page if needed
                        if (page === totalPages - 2 && currentPage < totalPages - 3) {
                            return <PaginationItem key={`ellipsis-2`}><PaginationEllipsis/></PaginationItem>;
                        }

                        return null;
                    }).filter(Boolean)
                }
                <PaginationItem>
                    <PaginationNext onClick={() => {
                        if (currentPage < totalPages) {
                            setCurrentPage(currentPage + 1);
                        }
                    }}/>
                </PaginationItem>
            </PaginationContent>
        </Pagination>
    );
}
