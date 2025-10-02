"""
Authi 1.0 Query Interface

A user-friendly interface for querying the Authi 1.0 model to retrieve
treatment information for endocrine and metabolic disorders.
"""

import json
from typing import Dict, List, Optional
from authi_model import AuthiModel
import logging

logger = logging.getLogger(__name__)

class AuthiInterface:
    """User-friendly interface for Authi 1.0 queries."""
    
    def __init__(self, model_path: str = "authi_model.json"):
        """Initialize the interface with a trained model."""
        self.model = AuthiModel()
        self.model_path = model_path
        self._load_model()
    
    def _load_model(self):
        """Load the trained model."""
        try:
            self.model.load_model(self.model_path)
            logger.info("Authi 1.0 model loaded successfully")
        except FileNotFoundError:
            logger.error(f"Model file not found: {self.model_path}")
            raise
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise
    
    def format_treatment_item(self, item: Dict) -> str:
        """Format a single treatment item for display."""
        description = item.get('description', 'N/A')
        code = item.get('code', 'N/A')
        coverage = item.get('coverage_count', 0)
        specialist = item.get('specialist_coverage')
        
        formatted = f"  • {description}"
        if code and code != 'N/A':
            formatted += f" (Code: {code})"
        formatted += f" - Coverage: {coverage} times"
        if specialist is not None:
            formatted += f", Specialist coverage: {specialist}"
        
        return formatted
    
    def format_basket(self, basket: Dict, basket_name: str) -> str:
        """Format a treatment basket for display."""
        if not basket or not basket.get('items'):
            return f"\n{basket_name}:\n  No items available"
        
        formatted = f"\n{basket_name}:\n"
        for item in basket['items']:
            formatted += self.format_treatment_item(item) + "\n"
        
        return formatted
    
    def query_condition(self, condition_name: str) -> str:
        """Query a condition and return formatted results."""
        result = self.model.query_condition(condition_name)
        
        if not result:
            available_conditions = self.model.list_conditions()
            return f"""
Condition '{condition_name}' not found.

Available conditions:
{', '.join(available_conditions)}

Please check the spelling or try a partial match.
"""
        
        # Format the response
        response = f"""
=== {result['condition_name'].upper()} ===

ICD Codes: {', '.join(result['icd_codes'])}

{self.format_basket(result['diagnostic_basket'], 'DIAGNOSTIC BASKET')}
{self.format_basket(result['ongoing_management_basket'], 'ONGOING MANAGEMENT BASKET')}
"""
        
        return response
    
    def get_diagnostic_basket(self, condition_name: str) -> str:
        """Get only the diagnostic basket for a condition."""
        basket = self.model.get_diagnostic_basket(condition_name)
        
        if not basket:
            return f"Diagnostic basket not found for condition: {condition_name}"
        
        return f"""
=== DIAGNOSTIC BASKET FOR {condition_name.upper()} ===
{self.format_basket(basket, 'Diagnostic Procedures and Tests')}
"""
    
    def get_ongoing_management_basket(self, condition_name: str) -> str:
        """Get only the ongoing management basket for a condition."""
        basket = self.model.get_ongoing_management_basket(condition_name)
        
        if not basket:
            return f"Ongoing management basket not found for condition: {condition_name}"
        
        return f"""
=== ONGOING MANAGEMENT BASKET FOR {condition_name.upper()} ===
{self.format_basket(basket, 'Ongoing Management Procedures and Tests')}
"""
    
    def list_conditions(self) -> str:
        """List all available conditions."""
        conditions = self.model.list_conditions()
        
        if not conditions:
            return "No conditions available in the model."
        
        return f"""
=== AVAILABLE CONDITIONS ===

{chr(10).join(f"• {condition}" for condition in sorted(conditions))}

Total: {len(conditions)} conditions
"""
    
    def search_conditions(self, search_term: str) -> str:
        """Search for conditions containing the search term."""
        all_conditions = self.model.list_conditions()
        search_term_lower = search_term.lower()
        
        matching_conditions = [
            condition for condition in all_conditions
            if search_term_lower in condition.lower()
        ]
        
        if not matching_conditions:
            return f"No conditions found matching '{search_term}'"
        
        return f"""
=== SEARCH RESULTS FOR '{search_term}' ===

{chr(10).join(f"• {condition}" for condition in sorted(matching_conditions))}

Found: {len(matching_conditions)} matching conditions
"""
    
    def get_model_info(self) -> str:
        """Get information about the model."""
        stats = self.model.get_model_stats()
        
        return f"""
=== AUTHI 1.0 MODEL INFORMATION ===

Model Status: {'Trained' if self.model.is_trained else 'Not Trained'}
Total Conditions: {stats.get('total_conditions', 0)}
Total Diagnostic Items: {stats.get('total_diagnostic_items', 0)}
Total Ongoing Management Items: {stats.get('total_ongoing_items', 0)}
Model File: {self.model_path}

Available Conditions:
{chr(10).join(f"• {condition}" for condition in stats.get('conditions', []))}
"""

def interactive_mode():
    """Run the interface in interactive mode."""
    print("=== AUTHI 1.0 INTERACTIVE MODE ===")
    print("Type 'help' for available commands, 'quit' to exit")
    
    try:
        interface = AuthiInterface()
    except Exception as e:
        print(f"Error initializing Authi 1.0: {e}")
        return
    
    while True:
        try:
            user_input = input("\nAuthi 1.0> ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("Goodbye!")
                break
            
            if user_input.lower() == 'help':
                print("""
Available commands:
  query <condition>     - Get full treatment information for a condition
  diagnostic <condition> - Get only diagnostic basket for a condition
  ongoing <condition>   - Get only ongoing management basket for a condition
  list                  - List all available conditions
  search <term>         - Search for conditions containing a term
  info                  - Show model information
  help                  - Show this help message
  quit/exit/q           - Exit the program

Examples:
  query addison's disease
  diagnostic diabetes mellitus type 1
  ongoing hypothyroidism
  search diabetes
                """)
                continue
            
            if user_input.lower() == 'list':
                print(interface.list_conditions())
                continue
            
            if user_input.lower() == 'info':
                print(interface.get_model_info())
                continue
            
            # Parse commands
            parts = user_input.split(' ', 1)
            command = parts[0].lower()
            
            if len(parts) < 2:
                print("Please provide a condition name or search term.")
                continue
            
            condition_or_term = parts[1]
            
            if command == 'query':
                print(interface.query_condition(condition_or_term))
            elif command == 'diagnostic':
                print(interface.get_diagnostic_basket(condition_or_term))
            elif command == 'ongoing':
                print(interface.get_ongoing_management_basket(condition_or_term))
            elif command == 'search':
                print(interface.search_conditions(condition_or_term))
            else:
                print(f"Unknown command: {command}. Type 'help' for available commands.")
        
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")

def main():
    """Main function for command-line usage."""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python authi_interface.py <command> [arguments]")
        print("Commands:")
        print("  interactive  - Start interactive mode")
        print("  query <condition> - Query a condition")
        print("  list         - List all conditions")
        print("  info         - Show model information")
        return
    
    command = sys.argv[1].lower()
    
    try:
        interface = AuthiInterface()
    except Exception as e:
        print(f"Error initializing Authi 1.0: {e}")
        return 1
    
    if command == 'interactive':
        interactive_mode()
    elif command == 'query' and len(sys.argv) > 2:
        condition = ' '.join(sys.argv[2:])
        print(interface.query_condition(condition))
    elif command == 'list':
        print(interface.list_conditions())
    elif command == 'info':
        print(interface.get_model_info())
    else:
        print("Invalid command. Use 'interactive' for interactive mode.")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())