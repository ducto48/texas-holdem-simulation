import random
import numpy as np
import matplotlib.pyplot as plt
from treys import Deck, Evaluator, Card
from collections import defaultdict

def is_royal_flush(board, player_cards):
    all_cards = board + player_cards
    suits = defaultdict(list)
    for c in all_cards:
        suit = Card.get_suit_int(c)
        rank = Card.get_rank_int(c)
        suits[suit].append(rank)
    
    royal_ranks = {8, 9, 10, 11, 12}
    for suit, ranks in suits.items():
        if len(ranks) >= 5 and royal_ranks.issubset(set(ranks)):
            return True
    return False

def run_monte_carlo_simulation(num_simulations=100000, num_players=5, my_cards_str=['As', 'Ah']):
    evaluator = Evaluator()
    
    hand_rank_names = [
        'Royal Flush', 'Str. Flush', 'Four of a Kind', 'Full House', 'Flush', 
        'Str.', 'Three of a Kind', 'Two Pair', 'Pair', 'High Card'
    ]
    
    stats = []
    for p in range(num_players):
        stats.append({
            'wins': 0,
            'losses': 0,
            'ties': 0,
            'hand_wins': {hand: 0 for hand in hand_rank_names},
            'hand_losses': {hand: 0 for hand in hand_rank_names}
        })
        
    my_cards = [Card.new(c) for c in my_cards_str]
    
    print(f"Probíhá výpočet {num_simulations} her pro {num_players} hráčů (může to trvat několik sekund)...")
    
    for _ in range(num_simulations):
        deck = Deck()
        
        for c in my_cards:
            if c in deck.cards:
                deck.cards.remove(c)
                
        players_hands = [my_cards]
        for p in range(1, num_players):
            p_cards = deck.draw(2)
            players_hands.append(p_cards)
            
        board = deck.draw(5)
        
        scores = []
        for p_cards in players_hands:
            score = evaluator.evaluate(board, p_cards)
            scores.append(score)
            
        min_score = min(scores)
        winners = [i for i, s in enumerate(scores) if s == min_score]
        
        for p in range(num_players):
            p_score = evaluator.evaluate(board, players_hands[p])
            class_int = evaluator.get_rank_class(p_score)
            
            if class_int == 1:
                if is_royal_flush(board, players_hands[p]):
                    hand_name = 'Royal Flush'
                else:
                    hand_name = 'Str. Flush'
            else:
                rank_mapping = {
                    2: 'Four of a Kind', 3: 'Full House', 4: 'Flush',
                    5: 'Str.', 6: 'Three of a Kind', 7: 'Two Pair', 8: 'Pair', 9: 'High Card'
                }
                hand_name = rank_mapping.get(class_int, 'High Card')
            
            if len(winners) > 1:
                if p in winners:
                    stats[p]['ties'] += 1
                else:
                    stats[p]['losses'] += 1
                    stats[p]['hand_losses'][hand_name] += 1
            else:
                if p in winners:
                    stats[p]['wins'] += 1
                    stats[p]['hand_wins'][hand_name] += 1
                else:
                    stats[p]['losses'] += 1
                    stats[p]['hand_losses'][hand_name] += 1

    return stats, hand_rank_names

def plot_combined_stats(stats, hand_rank_names, num_simulations, num_players, my_cards_str):
    cols = min(num_players, 2)
    rows = (num_players + cols - 1) // cols
    
    fig, axes = plt.subplots(rows, cols, figsize=(14, 6.5 * rows))
    if num_players == 1:
        axes = np.array([axes])
    axes = axes.flatten()
    
    x = np.arange(len(hand_rank_names))
    width = 0.35
    
    for p in range(num_players):
        ax = axes[p]
        name = "Hlavní hráč (Ty)" if p == 0 else f"Soupeř {p}"
        
        wins_data = [stats[p]['hand_wins'][h] for h in hand_rank_names]
        losses_data = [stats[p]['hand_losses'][h] for h in hand_rank_names]
        
        ax.bar(x - width/2, wins_data, width, label='Výhry', color='#2ecc71')
        ax.bar(x + width/2, losses_data, width, label='Prohry', color='#e74c3c')
        
        ax.set_title(f"{name} (Výhry: {stats[p]['wins']} | Prohry: {stats[p]['losses']})", fontsize=12, fontweight='bold')
        ax.set_ylabel('Počet her')
        ax.set_xticks(x)
        ax.set_xticklabels(hand_rank_names, rotation=45, ha='right')
        ax.legend()
        ax.grid(axis='y', linestyle='--', alpha=0.7)
        
    for j in range(num_players, len(axes)):
        fig.delaxes(axes[j])
        
    fig.text(0.5, 0.96, f"Komplexní analýza výher a proher pro {num_players} hráčů (Celkem her: {num_simulations:,}, Karty: {my_cards_str})", 
             ha='center', fontsize=13, fontweight='bold')
             
    plt.tight_layout(rect=[0, 0.03, 1, 0.93])
    plt.show()

if __name__ == "__main__":
    NUM_SIMULATIONS = 100000  # změnit dle potřeby
    NUM_PLAYERS = 2
    MY_CARDS = ['2s', '7h']  
    
    stats, hand_rank_names = run_monte_carlo_simulation(NUM_SIMULATIONS, NUM_PLAYERS, MY_CARDS)
    
    for p in range(NUM_PLAYERS):
        name = "Hlavní hráč (Ty)" if p == 0 else f"Soupeř {p}"
        w = stats[p]['wins']
        l = stats[p]['losses']
        t = stats[p]['ties']
        print(f"\n--- {name} ---")
        print(f" Výhry: {w} ({w/NUM_SIMULATIONS*100:.2f}%), Prohry: {l} ({l/NUM_SIMULATIONS*100:.2f}%), Remízy: {t}")
        print(" Detaily podle kombinací:")
        for hand_name in hand_rank_names:
            hw = stats[p]['hand_wins'][hand_name]
            hl = stats[p]['hand_losses'][hand_name]
            if hw > 0 or hl > 0:
                print(f"   - {hand_name}: Výhry: {hw}, Prohry: {hl}")
                
    plot_combined_stats(stats, hand_rank_names, NUM_SIMULATIONS, NUM_PLAYERS, MY_CARDS)
